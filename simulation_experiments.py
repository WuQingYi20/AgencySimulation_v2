"""
Simulation Experiments for Endogenous Agency Model
===================================================

This module implements the three comparison experiments from Part 3:

Experiment 1: Inertia Test (Standard Model, alpha ≈ 0)
Experiment 2: Agency Shock (K increases over time)
Experiment 3: Policy Synergy (Carbon Tax + Agency)

Each experiment generates visualizations for the paper.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from endogenous_agency_model import (
    EndogenousAgencyModel,
    ModelParameters,
    CalibrationModule,
    SimulationEngine,
    AgentState
)


def setup_plot_style():
    """Configure matplotlib for publication-quality figures."""
    plt.rcParams.update({
        'font.size': 11,
        'axes.labelsize': 12,
        'axes.titlesize': 13,
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        'legend.fontsize': 10,
        'figure.figsize': (10, 6),
        'axes.grid': True,
        'grid.alpha': 0.3,
        'lines.linewidth': 2
    })


# =============================================================================
# Experiment 1: Inertia Test
# =============================================================================

def run_inertia_test(save_fig: bool = True) -> dict:
    """
    Experiment 1: Inertia Test (The Inertia Test)

    Setting: Fixed alpha ≈ 0 (Standard Model), K = 0
    Input: Gradually increase Carbon Tax
    Expected: Even with high tax, agent remains Brown (Cost + Loss Aversion > Tax)

    Returns:
        Dictionary with results
    """
    print("\n" + "=" * 60)
    print("EXPERIMENT 1: INERTIA TEST")
    print("Testing behavior under standard model (no agency)")
    print("=" * 60)

    # Carbon tax range
    tax_levels = np.linspace(0, 0.35, 50)

    # Track adoption decisions
    adoption_rates = []
    utility_differentials = []

    for tax in tax_levels:
        # Create model with this tax level
        params = CalibrationModule.get_calibrated_parameters()
        params.carbon_tax = tax
        model = EndogenousAgencyModel(params)

        # Agent starts as Brown consumer with status quo reference
        initial_ref = model.material_utility(0)  # Brown consumption as reference

        # At K=0, identity stays traditional
        state = AgentState(
            reference_point=initial_ref + tax,  # Reference before tax
            action=0,
            identity=0,
            K=0.0,
            alpha=model.compute_alpha(0)
        )

        # Calculate utility differential
        u_brown = model.total_utility(0, state.reference_point, state.identity)
        u_green = model.total_utility(1, state.reference_point, state.identity)
        diff = u_green - u_brown

        utility_differentials.append(diff)

        # Decision
        if diff > 0:
            adoption_rates.append(1.0)
        else:
            adoption_rates.append(0.0)

    # Find critical tax level where adoption happens
    adoption_array = np.array(adoption_rates)
    if np.any(adoption_array > 0):
        critical_tax = tax_levels[np.argmax(adoption_array > 0)]
    else:
        critical_tax = None

    print(f"\nResults:")
    print(f"  Tax Range Tested: 0 to {tax_levels[-1]:.2f}")
    print(f"  Critical Tax (if any): {critical_tax}")
    print(f"  Max Adoption Rate: {max(adoption_rates):.1%}")

    if critical_tax:
        print(f"  -> Agent switches to Green at tax = {critical_tax:.3f}")
    else:
        print(f"  -> Agent NEVER switches to Green (demonstrates inertia)")

    # Create visualization
    if save_fig:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))

        # Plot 1: Adoption Rate vs Carbon Tax
        ax1 = axes[0]
        ax1.plot(tax_levels, adoption_rates, 'b-', linewidth=2.5, label='Standard Model (K=0)')
        ax1.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
        ax1.set_xlabel('Carbon Tax')
        ax1.set_ylabel('Green Adoption Rate')
        ax1.set_title('Experiment 1: Inertia Under Standard Model')
        ax1.set_ylim(-0.05, 1.05)
        ax1.legend()
        ax1.text(0.15, 0.3, 'Loss Aversion\nBlocks Transition',
                 fontsize=10, style='italic',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        # Plot 2: Utility Differential
        ax2 = axes[1]
        ax2.plot(tax_levels, utility_differentials, 'r-', linewidth=2.5)
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax2.fill_between(tax_levels, utility_differentials, 0,
                         where=np.array(utility_differentials) < 0,
                         color='red', alpha=0.2, label='Brown Preferred')
        ax2.fill_between(tax_levels, utility_differentials, 0,
                         where=np.array(utility_differentials) >= 0,
                         color='green', alpha=0.2, label='Green Preferred')
        ax2.set_xlabel('Carbon Tax')
        ax2.set_ylabel('U(Green) - U(Brown)')
        ax2.set_title('Utility Differential')
        ax2.legend()

        plt.tight_layout()
        plt.savefig('experiment1_inertia.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"\n  Figure saved: experiment1_inertia.png")

    return {
        'tax_levels': tax_levels,
        'adoption_rates': adoption_rates,
        'utility_differentials': utility_differentials,
        'critical_tax': critical_tax
    }


# =============================================================================
# Experiment 2: Agency Shock
# =============================================================================

def run_agency_shock_test(save_fig: bool = True) -> dict:
    """
    Experiment 2: Agency Shock

    Setting: Low/No Carbon Tax, K increases over time
    Process:
        - When K < K*: alpha low, reference anchored, no action
        - When K crosses K*: alpha spikes, reference shifts, adoption explodes

    Expected: S-shaped adoption curve even without high carbon tax

    Returns:
        Dictionary with results
    """
    print("\n" + "=" * 60)
    print("EXPERIMENT 2: AGENCY SHOCK")
    print("Testing behavior as Common Knowledge (K) increases")
    print("=" * 60)

    # Parameters
    T = 50  # Time periods
    params = CalibrationModule.get_calibrated_parameters()
    params.carbon_tax = 0.02  # Minimal carbon tax

    # K trajectory: gradual increase
    K_trajectory = np.zeros(T)
    for t in range(T):
        K_trajectory[t] = min(1.0, t / (T - 10))  # Reaches 1.0 at t=40

    # Run simulation
    model = EndogenousAgencyModel(params)

    # Track dynamics
    reference_points = np.zeros(T)
    actions = np.zeros(T)
    alphas = np.zeros(T)
    identities = np.zeros(T)

    # Initialize
    initial_ref = model.material_utility(0)
    state = AgentState(
        reference_point=initial_ref,
        action=0,
        identity=0,
        K=0,
        alpha=0
    )

    expected_green = model.material_utility(1)

    for t in range(T):
        # Update K
        state.K = K_trajectory[t]
        state.alpha = model.compute_alpha(state.K)

        # Identity shifts when K crosses threshold
        if state.K > params.K_star * 0.8:  # Slightly before tipping
            state.identity = 1

        # Update reference point (key dynamics)
        new_ref = model.update_reference_point(
            state.reference_point,
            expected_green,
            state.K
        )

        # Record before update
        reference_points[t] = state.reference_point
        alphas[t] = state.alpha
        identities[t] = state.identity

        # Choose action - now includes alpha in utility calculation
        u_brown = model.total_utility(0, state.reference_point, state.identity, state.alpha)
        u_green = model.total_utility(1, state.reference_point, state.identity, state.alpha)
        action = 1 if u_green > u_brown else 0
        actions[t] = action

        # Update for next period
        state.reference_point = new_ref

    # Find transition point
    if np.any(actions > 0):
        transition_point = np.argmax(actions > 0)
        transition_K = K_trajectory[transition_point]
    else:
        transition_point = None
        transition_K = None

    print(f"\nResults:")
    print(f"  Carbon Tax: {params.carbon_tax:.2f} (minimal)")
    print(f"  K Threshold (K*): {params.K_star}")
    print(f"  Transition occurs at t={transition_point}, K={transition_K:.2f}" if transition_point else "  No transition")
    print(f"  Final Adoption: {actions[-1]:.0f}")

    # Create visualization
    if save_fig:
        fig = plt.figure(figsize=(14, 10))
        gs = GridSpec(2, 2, figure=fig)

        # Plot 1: K trajectory and Alpha
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.plot(range(T), K_trajectory, 'b-', linewidth=2, label='Common Knowledge (K)')
        ax1.plot(range(T), alphas, 'r--', linewidth=2, label='Agency (alpha)')
        ax1.axhline(y=params.K_star, color='gray', linestyle=':', label=f'K* = {params.K_star}')
        if transition_point:
            ax1.axvline(x=transition_point, color='green', linestyle='--', alpha=0.7)
        ax1.set_xlabel('Time')
        ax1.set_ylabel('Value')
        ax1.set_title('Common Knowledge and Agency Dynamics')
        ax1.legend()
        ax1.set_ylim(-0.05, 1.1)

        # Plot 2: Reference Point Shift (The Key Insight)
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.plot(range(T), reference_points, 'purple', linewidth=2.5, label='Reference Point (r_t)')
        ax2.axhline(y=initial_ref, color='brown', linestyle='--', alpha=0.7, label=f'Brown Ref = {initial_ref:.2f}')
        ax2.axhline(y=expected_green, color='green', linestyle='--', alpha=0.7, label=f'Green Ref = {expected_green:.2f}')
        if transition_point:
            ax2.axvline(x=transition_point, color='green', linestyle='--', alpha=0.7, label='Transition')
        ax2.set_xlabel('Time')
        ax2.set_ylabel('Reference Point')
        ax2.set_title('Reference Point Dynamics (The Agency Equation)')
        ax2.legend(loc='right')

        # Plot 3: Adoption (S-curve)
        ax3 = fig.add_subplot(gs[1, 0])
        # Use cumulative moving average for smoother visualization
        adoption_smooth = np.convolve(actions, np.ones(5)/5, mode='same')
        ax3.plot(range(T), actions, 'go', markersize=8, alpha=0.6, label='Action (0=Brown, 1=Green)')
        ax3.fill_between(range(T), 0, actions, color='green', alpha=0.3)
        if transition_point:
            ax3.axvline(x=transition_point, color='red', linestyle='--', alpha=0.7, label='Tipping Point')
        ax3.set_xlabel('Time')
        ax3.set_ylabel('Action')
        ax3.set_title('Green Adoption (S-Shaped Transition)')
        ax3.set_ylim(-0.1, 1.3)
        ax3.legend()

        # Plot 4: Phase Diagram
        ax4 = fig.add_subplot(gs[1, 1])
        colors = ['brown' if a == 0 else 'green' for a in actions]
        ax4.scatter(K_trajectory, reference_points, c=colors, s=50, alpha=0.7)
        ax4.axvline(x=params.K_star, color='gray', linestyle=':', label=f'K* = {params.K_star}')
        ax4.axhline(y=(initial_ref + expected_green) / 2, color='gray', linestyle='--', alpha=0.5)
        ax4.set_xlabel('Common Knowledge (K)')
        ax4.set_ylabel('Reference Point')
        ax4.set_title('Phase Diagram: K vs Reference Point')
        ax4.annotate('Agency\nShock', xy=(params.K_star, 0.92), fontsize=10,
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

        plt.tight_layout()
        plt.savefig('experiment2_agency_shock.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"\n  Figure saved: experiment2_agency_shock.png")

    return {
        'K_trajectory': K_trajectory,
        'reference_points': reference_points,
        'actions': actions,
        'alphas': alphas,
        'transition_point': transition_point,
        'transition_K': transition_K
    }


# =============================================================================
# Experiment 3: Policy Synergy
# =============================================================================

def run_policy_synergy_test(save_fig: bool = True) -> dict:
    """
    Experiment 3: Policy Synergy

    Comparison: "Carbon Tax Only" vs "Carbon Tax + Agency Intervention"

    Expected: With Agency, the same emission reduction requires lower carbon tax
    Conclusion: "Building 'We' reduces the marginal abatement cost"

    Returns:
        Dictionary with results
    """
    print("\n" + "=" * 60)
    print("EXPERIMENT 3: POLICY SYNERGY")
    print("Comparing 'Tax Only' vs 'Tax + Agency'")
    print("=" * 60)

    # Tax range
    tax_levels = np.linspace(0, 0.35, 30)

    # Simulate for different K levels
    K_scenarios = {
        'No Agency (K=0)': 0.0,
        'Low Agency (K=0.3)': 0.3,
        'Medium Agency (K=0.5)': 0.5,
        'High Agency (K=0.7)': 0.7,
        'Full Agency (K=1.0)': 1.0
    }

    results = {}
    critical_taxes = {}

    T_sim = 30  # Simulation periods to let reference point adjust

    for scenario_name, K_level in K_scenarios.items():
        adoption_at_tax = []

        for tax in tax_levels:
            # Create model
            params = CalibrationModule.get_calibrated_parameters()
            params.carbon_tax = tax
            model = EndogenousAgencyModel(params)

            # K trajectory: constant at scenario level
            K_trajectory = np.full(T_sim, K_level)

            # Simulate
            engine = SimulationEngine(model)
            result = engine.simulate_agent_trajectory(
                T=T_sim,
                K_trajectory=K_trajectory
            )

            # Take final adoption
            final_adoption = result['actions'][-1]
            adoption_at_tax.append(final_adoption)

        results[scenario_name] = np.array(adoption_at_tax)

        # Find critical tax where adoption happens
        if np.any(np.array(adoption_at_tax) > 0):
            idx = np.argmax(np.array(adoption_at_tax) > 0)
            critical_taxes[scenario_name] = tax_levels[idx]
        else:
            critical_taxes[scenario_name] = None

    # Print results
    print(f"\nCritical Carbon Tax by Scenario:")
    for scenario, tax in critical_taxes.items():
        if tax is not None:
            print(f"  {scenario}: Tax = {tax:.3f}")
        else:
            print(f"  {scenario}: No transition at any tax level tested")

    # Calculate savings
    base_tax = critical_taxes.get('No Agency (K=0)')
    if base_tax is not None:
        print(f"\nTax Savings from Agency Intervention:")
        for scenario, tax in critical_taxes.items():
            if tax is not None and scenario != 'No Agency (K=0)':
                savings = base_tax - tax
                savings_pct = (savings / base_tax) * 100
                print(f"  {scenario}: Saves {savings:.3f} ({savings_pct:.1f}%)")

    # Create visualization
    if save_fig:
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # Plot 1: Adoption curves for each scenario
        ax1 = axes[0]
        colors = plt.cm.viridis(np.linspace(0, 1, len(K_scenarios)))
        for i, (scenario, adoption) in enumerate(results.items()):
            ax1.plot(tax_levels, adoption, color=colors[i], linewidth=2, label=scenario)
            if critical_taxes[scenario] is not None:
                ax1.axvline(x=critical_taxes[scenario], color=colors[i], linestyle=':', alpha=0.5)

        ax1.set_xlabel('Carbon Tax')
        ax1.set_ylabel('Green Adoption Rate')
        ax1.set_title('Policy Synergy: Agency Reduces Required Tax')
        ax1.legend(loc='lower right')
        ax1.set_ylim(-0.05, 1.1)

        # Plot 2: Critical tax vs K level
        ax2 = axes[1]
        K_values = list(K_scenarios.values())
        tax_values = [critical_taxes[s] if critical_taxes[s] is not None else 0.35
                      for s in K_scenarios.keys()]

        bars = ax2.bar(range(len(K_scenarios)), tax_values, color=colors)
        ax2.set_xticks(range(len(K_scenarios)))
        ax2.set_xticklabels([f'K={k}' for k in K_values], rotation=45)
        ax2.set_ylabel('Critical Carbon Tax')
        ax2.set_title('Tax Required for Green Transition')

        # Add percentage labels
        if base_tax is not None:
            for i, (bar, tax) in enumerate(zip(bars, tax_values)):
                if tax < base_tax:
                    pct = (1 - tax/base_tax) * 100
                    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                             f'-{pct:.0f}%', ha='center', fontsize=9)

        plt.tight_layout()
        plt.savefig('experiment3_policy_synergy.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"\n  Figure saved: experiment3_policy_synergy.png")

    return {
        'tax_levels': tax_levels,
        'results': results,
        'critical_taxes': critical_taxes
    }


# =============================================================================
# Summary Dashboard
# =============================================================================

def create_summary_dashboard():
    """Create a comprehensive summary figure with all key insights."""

    print("\n" + "=" * 60)
    print("CREATING SUMMARY DASHBOARD")
    print("=" * 60)

    setup_plot_style()

    fig = plt.figure(figsize=(16, 12))
    gs = GridSpec(3, 3, figure=fig, hspace=0.35, wspace=0.3)

    # ---- Row 1: Model Components ----

    # 1a: Sigmoid Agency Function
    ax1a = fig.add_subplot(gs[0, 0])
    params = CalibrationModule.get_calibrated_parameters()
    K_range = np.linspace(0, 1, 100)
    alphas = [params.alpha_max / (1 + np.exp(-params.k_steepness * (K - params.K_star)))
              for K in K_range]
    ax1a.plot(K_range, alphas, 'b-', linewidth=2.5)
    ax1a.axvline(x=params.K_star, color='red', linestyle='--', alpha=0.7, label=f'K* = {params.K_star}')
    ax1a.axhline(y=params.alpha_max/2, color='gray', linestyle=':', alpha=0.5)
    ax1a.fill_between(K_range, 0, alphas, alpha=0.2)
    ax1a.set_xlabel('Common Knowledge (K)')
    ax1a.set_ylabel('Agency (alpha)')
    ax1a.set_title('Agency Function: Sigmoid Tipping Point')
    ax1a.legend()

    # 1b: Gain-Loss Utility
    ax1b = fig.add_subplot(gs[0, 1])
    x_range = np.linspace(-0.3, 0.3, 100)
    gain_loss = [x if x >= 0 else params.lambda_loss * x for x in x_range]
    ax1b.plot(x_range, gain_loss, 'purple', linewidth=2.5)
    ax1b.axhline(y=0, color='black', linewidth=0.5)
    ax1b.axvline(x=0, color='black', linewidth=0.5)
    ax1b.fill_between(x_range, gain_loss, 0, where=np.array(x_range) < 0,
                      color='red', alpha=0.2, label='Loss Domain')
    ax1b.fill_between(x_range, gain_loss, 0, where=np.array(x_range) >= 0,
                      color='green', alpha=0.2, label='Gain Domain')
    ax1b.set_xlabel('x = m(c) - m(r)')
    ax1b.set_ylabel('mu(x)')
    ax1b.set_title(f'Prospect Theory: Loss Aversion (lambda={params.lambda_loss})')
    ax1b.legend()

    # 1c: Parameter Table
    ax1c = fig.add_subplot(gs[0, 2])
    ax1c.axis('off')
    param_text = """
    Calibrated Parameters
    =====================

    Standard Parameters:
    - lambda (loss aversion): 2.25
      [Tversky & Kahneman, 1992]

    - delta (discount): 0.95
      [Standard economics]

    Agency Parameters:
    - K* (tipping point): 0.5
      [Centola, 2018]

    - alpha_max: 0.9
      [Theoretical bound]

    - v_I (identity weight): 0.05
      [Calibrated to Balliet et al., 2014
       effect size d = 0.32]
    """
    ax1c.text(0.1, 0.9, param_text, transform=ax1c.transAxes,
              fontsize=10, verticalalignment='top', fontfamily='monospace',
              bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

    # ---- Row 2: Experiments 1 & 2 ----

    # 2a: Inertia Test (from Experiment 1)
    ax2a = fig.add_subplot(gs[1, 0])
    exp1 = run_inertia_test(save_fig=False)
    ax2a.plot(exp1['tax_levels'], exp1['adoption_rates'], 'b-', linewidth=2.5)
    ax2a.set_xlabel('Carbon Tax')
    ax2a.set_ylabel('Adoption Rate')
    ax2a.set_title('Exp 1: Inertia (K=0, Standard Model)')
    ax2a.set_ylim(-0.05, 1.1)
    ax2a.text(0.15, 0.5, 'Loss Aversion\nBlocks Change',
              fontsize=9, style='italic',
              bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    # 2b: Agency Shock - Reference Point (from Experiment 2)
    ax2b = fig.add_subplot(gs[1, 1])
    exp2 = run_agency_shock_test(save_fig=False)
    ax2b.plot(range(len(exp2['K_trajectory'])), exp2['reference_points'],
              'purple', linewidth=2.5, label='Reference Point')
    ax2b.plot(range(len(exp2['K_trajectory'])), exp2['K_trajectory'],
              'gray', linewidth=1.5, linestyle='--', label='K')
    if exp2['transition_point']:
        ax2b.axvline(x=exp2['transition_point'], color='green', linestyle='--',
                     alpha=0.7, label='Transition')
    ax2b.set_xlabel('Time')
    ax2b.set_ylabel('Value')
    ax2b.set_title('Exp 2: Reference Point Shift')
    ax2b.legend()

    # 2c: Agency Shock - Adoption
    ax2c = fig.add_subplot(gs[1, 2])
    ax2c.fill_between(range(len(exp2['actions'])), 0, exp2['actions'],
                      color='green', alpha=0.5, label='Green Adoption')
    ax2c.plot(range(len(exp2['alphas'])), exp2['alphas'],
              'r--', linewidth=2, label='Agency (alpha)')
    ax2c.set_xlabel('Time')
    ax2c.set_ylabel('Value')
    ax2c.set_title('Exp 2: S-Curve Adoption')
    ax2c.legend()
    ax2c.set_ylim(-0.05, 1.2)

    # ---- Row 3: Experiment 3 & Summary ----

    # 3a: Policy Synergy
    ax3a = fig.add_subplot(gs[2, 0:2])
    exp3 = run_policy_synergy_test(save_fig=False)
    colors = plt.cm.viridis(np.linspace(0, 1, len(exp3['results'])))
    for i, (scenario, adoption) in enumerate(exp3['results'].items()):
        ax3a.plot(exp3['tax_levels'], adoption, color=colors[i],
                  linewidth=2, label=scenario)
    ax3a.set_xlabel('Carbon Tax')
    ax3a.set_ylabel('Green Adoption Rate')
    ax3a.set_title('Exp 3: Policy Synergy - Agency Reduces Required Tax')
    ax3a.legend(loc='lower right', ncol=2)
    ax3a.set_ylim(-0.05, 1.1)

    # 3b: Key Insight Box
    ax3b = fig.add_subplot(gs[2, 2])
    ax3b.axis('off')
    insight_text = """
    KEY INSIGHTS
    ============

    1. INERTIA MECHANISM
       Loss aversion (lambda=2.25) creates
       behavioral lock-in at status quo

    2. AGENCY UNLOCKS CHANGE
       When K crosses K*, alpha spikes,
       reference point shifts to
       expectations, removing loss barrier

    3. POLICY SYNERGY
       "Building 'We' reduces the
        marginal abatement cost"

       -> Same reduction, lower tax
       -> S-curve adoption dynamics
       -> Explains real-world puzzles

    Core Equation:
    r_t = (1-alpha)*r_{t-1} + alpha*E[c]
    """
    ax3b.text(0.05, 0.95, insight_text, transform=ax3b.transAxes,
              fontsize=10, verticalalignment='top', fontfamily='monospace',
              bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))

    plt.suptitle('Endogenous Agency Model: Summary Dashboard', fontsize=14, fontweight='bold')
    plt.savefig('summary_dashboard.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"\n  Dashboard saved: summary_dashboard.png")


# =============================================================================
# Main Execution
# =============================================================================

def run_all_experiments():
    """Run all three experiments and generate figures."""
    setup_plot_style()

    print("\n" + "=" * 70)
    print("ENDOGENOUS AGENCY MODEL - SIMULATION EXPERIMENTS")
    print("Based on Koszegi-Rabin, Akerlof-Kranton, Balliet et al.")
    print("=" * 70)

    # Run experiments
    exp1_results = run_inertia_test()
    exp2_results = run_agency_shock_test()
    exp3_results = run_policy_synergy_test()

    # Create summary
    create_summary_dashboard()

    print("\n" + "=" * 70)
    print("ALL EXPERIMENTS COMPLETE")
    print("=" * 70)
    print("\nGenerated Figures:")
    print("  1. experiment1_inertia.png")
    print("  2. experiment2_agency_shock.png")
    print("  3. experiment3_policy_synergy.png")
    print("  4. summary_dashboard.png")

    return {
        'experiment1': exp1_results,
        'experiment2': exp2_results,
        'experiment3': exp3_results
    }


if __name__ == "__main__":
    results = run_all_experiments()
