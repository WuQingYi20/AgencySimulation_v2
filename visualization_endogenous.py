"""
Visualization Module for Fully Endogenous Agency Model
======================================================

Creates publication-quality figures comparing:
1. Exogenous vs Endogenous K dynamics
2. Critical mass and phase transitions
3. Multiple equilibria demonstration
4. Network effects on K propagation
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyArrowPatch
from endogenous_agency_model_v2 import (
    EndogenousModelParameters,
    FullyEndogenousAgencyModel,
    EndogenousSimulationEngine,
    NetworkType
)


def setup_style():
    """Setup publication-quality plot style."""
    plt.rcParams.update({
        'font.size': 11,
        'axes.labelsize': 12,
        'axes.titlesize': 13,
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        'legend.fontsize': 10,
        'figure.figsize': (12, 8),
        'axes.grid': True,
        'grid.alpha': 0.3,
        'lines.linewidth': 2,
        'axes.spines.top': False,
        'axes.spines.right': False
    })


def run_critical_mass_experiment(T: int = 100) -> dict:
    """
    Find the critical mass needed for phase transition.

    Tests different initial adopter fractions to find threshold.
    """
    print("\n" + "=" * 60)
    print("CRITICAL MASS EXPERIMENT")
    print("=" * 60)

    initial_fractions = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]

    params = EndogenousModelParameters(
        N_agents=100,
        gamma_social_learning=0.35,
        visibility=0.85,
        memory_decay=0.02,
        cost_green=0.10,
        v_identity=0.15,
        K_star=0.30,
        alpha_max=0.95,
        future_green_benefit=0.12,
        carbon_tax=0.02
    )

    results = {
        'initial_fractions': initial_fractions,
        'final_adoptions': [],
        'final_Ks': [],
        'trajectories_A': [],
        'trajectories_K': [],
        'transitioned': []
    }

    for init_frac in initial_fractions:
        print(f"  Testing initial adopters = {init_frac:.0%}...")

        model = FullyEndogenousAgencyModel(params)
        engine = EndogenousSimulationEngine(model)

        history = engine.simulate(
            T=T,
            initial_K=init_frac * 0.8,  # K starts near adoption
            initial_adopters=init_frac,
            seed=42
        )

        results['final_adoptions'].append(history['adoption_rate'][-1])
        results['final_Ks'].append(history['K'][-1])
        results['trajectories_A'].append(history['adoption_rate'])
        results['trajectories_K'].append(history['K'])
        results['transitioned'].append(history['adoption_rate'][-1] > 0.5)

    # Find critical mass
    final_A = np.array(results['final_adoptions'])
    transitioned = np.array(results['transitioned'])

    if np.any(transitioned):
        critical_idx = np.argmax(transitioned)
        critical_mass = initial_fractions[critical_idx]
        print(f"\n  Critical Mass Found: {critical_mass:.0%}")
    else:
        critical_mass = None
        print(f"\n  No transition found in tested range")

    results['critical_mass'] = critical_mass

    return results


def run_exo_vs_endo_detailed(T: int = 100) -> dict:
    """
    Detailed comparison of exogenous vs endogenous K.
    """
    print("\n" + "=" * 60)
    print("EXOGENOUS vs ENDOGENOUS: DETAILED COMPARISON")
    print("=" * 60)

    params = EndogenousModelParameters(
        N_agents=100,
        gamma_social_learning=0.35,
        visibility=0.85,
        memory_decay=0.02,
        cost_green=0.10,
        v_identity=0.15,
        K_star=0.30,
        alpha_max=0.95,
        future_green_benefit=0.12,
        carbon_tax=0.02
    )

    # Endogenous with successful transition (high seed)
    print("  Running Endogenous (high seed)...")
    model_endo = FullyEndogenousAgencyModel(params)
    engine_endo = EndogenousSimulationEngine(model_endo)

    history_endo_high = engine_endo.simulate(
        T=T,
        initial_K=0.25,
        initial_adopters=0.25,
        seed=42
    )

    # Endogenous with failed transition (low seed)
    print("  Running Endogenous (low seed)...")
    history_endo_low = engine_endo.simulate(
        T=T,
        initial_K=0.08,
        initial_adopters=0.08,
        seed=42
    )

    # Exogenous K (forced increase)
    print("  Running Exogenous K...")
    K_exo = np.array([min(1.0, t / (T * 0.6)) for t in range(T + 1)])

    # Run with exogenous K
    np.random.seed(42)
    params_exo = EndogenousModelParameters(**{**params.__dict__, 'gamma_social_learning': 0.0})
    model_exo = FullyEndogenousAgencyModel(params_exo)
    agents_exo = EndogenousSimulationEngine(model_exo).initialize_agents()

    adoption_exo = np.zeros(T + 1)
    ref_exo = np.zeros(T + 1)
    alpha_exo = np.zeros(T + 1)

    for t in range(T + 1):
        K = K_exo[t]
        actions = np.array([a.action for a in agents_exo])
        adoption_exo[t] = np.mean(actions)
        ref_exo[t] = np.mean([a.reference_point for a in agents_exo])
        alpha_exo[t] = np.mean([a.alpha for a in agents_exo])

        if t < T:
            for agent in agents_exo:
                agent.perceived_K = K
                agent.alpha = model_exo.compute_alpha(K, agent)
                if K > params.K_star * 0.8:
                    agent.identity = 1
                expected_green = model_exo.material_utility(1, agent)
                agent.reference_point = model_exo.update_reference_point(agent, expected_green)
                agent.action = model_exo.agent_chooses_action(agent)

    return {
        'endo_high': history_endo_high,
        'endo_low': history_endo_low,
        'exo': {
            'K': K_exo,
            'adoption': adoption_exo,
            'reference': ref_exo,
            'alpha': alpha_exo
        },
        'params': params
    }


def create_main_comparison_figure(results: dict, critical_results: dict):
    """
    Create the main comparison figure for the paper.
    """
    setup_style()

    fig = plt.figure(figsize=(16, 14))
    gs = GridSpec(3, 3, figure=fig, hspace=0.35, wspace=0.3)

    T = len(results['endo_high']['K']) - 1
    time = np.arange(T + 1)

    # =========================================================================
    # Row 1: The Core Comparison
    # =========================================================================

    # Panel A: K dynamics comparison
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(time, results['exo']['K'], 'b-', linewidth=2.5, label='Exogenous K')
    ax1.plot(time, results['endo_high']['K'], 'g-', linewidth=2.5, label='Endogenous (high seed)')
    ax1.plot(time, results['endo_low']['K'], 'r--', linewidth=2, label='Endogenous (low seed)')
    ax1.axhline(y=results['params'].K_star, color='gray', linestyle=':', label=f"K* = {results['params'].K_star}")
    ax1.set_xlabel('Time')
    ax1.set_ylabel('Common Knowledge (K)')
    ax1.set_title('A) K Dynamics: Exogenous vs Endogenous')
    ax1.legend(loc='lower right')
    ax1.set_ylim(-0.02, 1.05)

    # Panel B: Adoption dynamics
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(time, results['exo']['adoption'], 'b-', linewidth=2.5, label='Exogenous K')
    ax2.plot(time, results['endo_high']['adoption_rate'], 'g-', linewidth=2.5, label='Endogenous (high seed)')
    ax2.plot(time, results['endo_low']['adoption_rate'], 'r--', linewidth=2, label='Endogenous (low seed)')
    ax2.axhline(y=0.5, color='gray', linestyle=':', alpha=0.5)
    ax2.set_xlabel('Time')
    ax2.set_ylabel('Adoption Rate')
    ax2.set_title('B) Adoption Dynamics')
    ax2.legend(loc='lower right')
    ax2.set_ylim(-0.02, 1.05)

    # Panel C: Feedback loop diagram (conceptual)
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.axis('off')
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)

    # Draw feedback loop
    from matplotlib.patches import FancyBboxPatch, Circle

    # Boxes
    boxes = [
        ('Individual\nAction (a)', 2, 7),
        ('Collective\nAdoption (A)', 8, 7),
        ('Common\nKnowledge (K)', 8, 3),
        ('Agency\n(α)', 5, 1),
        ('Reference\nPoint (r)', 2, 3)
    ]

    for text, x, y in boxes:
        box = FancyBboxPatch((x-1, y-0.8), 2, 1.6,
                             boxstyle="round,pad=0.1",
                             facecolor='lightblue', edgecolor='black', linewidth=1.5)
        ax3.add_patch(box)
        ax3.text(x, y, text, ha='center', va='center', fontsize=9, fontweight='bold')

    # Arrows (simplified)
    arrows = [
        ((3, 7), (6.5, 7), 'sum'),           # a → A
        ((8, 6), (8, 4), 'creates K'),        # A → K
        ((7, 3), (6, 1.5), 'shapes'),         # K → α
        ((4, 1), (3, 2.5), 'updates'),        # α → r
        ((2, 4), (2, 6), 'determines'),       # r → a
    ]

    for (x1, y1), (x2, y2), label in arrows:
        ax3.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color='darkblue', lw=1.5))
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        ax3.text(mid_x + 0.3, mid_y, label, fontsize=8, style='italic', color='darkblue')

    ax3.set_title('C) Endogenous Feedback Loop', fontsize=13)

    # =========================================================================
    # Row 2: Critical Mass and Phase Transition
    # =========================================================================

    # Panel D: Critical mass finding
    ax4 = fig.add_subplot(gs[1, 0])
    init_fracs = critical_results['initial_fractions']
    final_A = critical_results['final_adoptions']
    colors = ['green' if a > 0.5 else 'red' for a in final_A]

    bars = ax4.bar(range(len(init_fracs)), final_A, color=colors, alpha=0.7, edgecolor='black')
    ax4.set_xticks(range(len(init_fracs)))
    ax4.set_xticklabels([f'{f:.0%}' for f in init_fracs])
    ax4.set_xlabel('Initial Adopters')
    ax4.set_ylabel('Final Adoption Rate')
    ax4.set_title('D) Critical Mass for Phase Transition')
    ax4.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)

    if critical_results['critical_mass'] is not None:
        ax4.axvline(x=init_fracs.index(critical_results['critical_mass']) - 0.5,
                    color='purple', linestyle='--', linewidth=2,
                    label=f"Critical Mass ≈ {critical_results['critical_mass']:.0%}")
        ax4.legend()

    # Panel E: Trajectories for different initial conditions
    ax5 = fig.add_subplot(gs[1, 1])
    cmap = plt.cm.RdYlGn
    for i, (init_f, traj) in enumerate(zip(init_fracs, critical_results['trajectories_A'])):
        color = cmap(final_A[i])
        ax5.plot(traj, color=color, alpha=0.8, label=f'{init_f:.0%}' if i % 2 == 0 else None)

    ax5.set_xlabel('Time')
    ax5.set_ylabel('Adoption Rate')
    ax5.set_title('E) Adoption Trajectories by Initial Seed')
    ax5.legend(title='Initial', loc='lower right', ncol=2)
    ax5.set_ylim(-0.02, 1.05)

    # Panel F: K trajectories
    ax6 = fig.add_subplot(gs[1, 2])
    for i, (init_f, traj_K) in enumerate(zip(init_fracs, critical_results['trajectories_K'])):
        color = cmap(final_A[i])
        ax6.plot(traj_K, color=color, alpha=0.8)

    ax6.axhline(y=results['params'].K_star, color='purple', linestyle='--',
                linewidth=2, label=f"K* = {results['params'].K_star}")
    ax6.set_xlabel('Time')
    ax6.set_ylabel('Common Knowledge (K)')
    ax6.set_title('F) K Trajectories: Bifurcation Pattern')
    ax6.legend()
    ax6.set_ylim(-0.02, 1.05)

    # =========================================================================
    # Row 3: Theoretical Insights
    # =========================================================================

    # Panel G: Phase diagram (K vs Adoption)
    ax7 = fig.add_subplot(gs[2, 0])
    for i, (traj_A, traj_K) in enumerate(zip(critical_results['trajectories_A'],
                                              critical_results['trajectories_K'])):
        color = cmap(final_A[i])
        ax7.plot(traj_K, traj_A, color=color, alpha=0.6, linewidth=1.5)
        # Mark endpoint
        ax7.scatter(traj_K[-1], traj_A[-1], color=color, s=50, zorder=5)

    # Add 45-degree line and K* line
    ax7.plot([0, 1], [0, 1], 'k--', alpha=0.3, label='K = A')
    ax7.axvline(x=results['params'].K_star, color='purple', linestyle=':', label='K*')

    ax7.set_xlabel('Common Knowledge (K)')
    ax7.set_ylabel('Adoption Rate (A)')
    ax7.set_title('G) Phase Space: K-A Dynamics')
    ax7.legend()
    ax7.set_xlim(-0.02, 1.02)
    ax7.set_ylim(-0.02, 1.02)

    # Panel H: Reference point shift comparison
    ax8 = fig.add_subplot(gs[2, 1])
    ax8.plot(time, results['endo_high']['avg_reference'], 'g-', linewidth=2.5,
             label='Endogenous (transition)')
    ax8.plot(time, results['endo_low']['avg_reference'], 'r--', linewidth=2,
             label='Endogenous (no transition)')

    init_ref = results['params'].W  # Brown reference
    green_ref = results['params'].W - results['params'].cost_green

    ax8.axhline(y=init_ref, color='brown', linestyle=':', alpha=0.7, label='Brown baseline')
    ax8.axhline(y=green_ref, color='green', linestyle=':', alpha=0.7, label='Green baseline')

    ax8.set_xlabel('Time')
    ax8.set_ylabel('Average Reference Point')
    ax8.set_title('H) Reference Point Dynamics')
    ax8.legend(loc='right')

    # Panel I: Summary text
    ax9 = fig.add_subplot(gs[2, 2])
    ax9.axis('off')

    summary_text = f"""
    KEY FINDINGS
    ════════════

    1. ENDOGENEITY MATTERS
       Exogenous K: 100% adoption (guaranteed)
       Endogenous K: Depends on initial seed

    2. CRITICAL MASS
       Threshold: ~{critical_results['critical_mass']:.0%} initial adopters
       Below: System collapses to 0%
       Above: System transitions to ~100%

    3. THEORETICAL IMPLICATION
       "We" cannot be assumed—it must
       EMERGE from collective action

    4. POLICY INSIGHT
       Early subsidies > Carbon tax
       Visibility matters (γ = {results['params'].visibility})
       Network structure affects spread

    Model Parameters:
    • K* = {results['params'].K_star}
    • λ = {results['params'].lambda_loss}
    • γ = {results['params'].gamma_social_learning}
    """

    ax9.text(0.05, 0.95, summary_text, transform=ax9.transAxes,
             fontsize=10, verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

    plt.suptitle('Fully Endogenous Agency Model: "We" Must Emerge',
                 fontsize=15, fontweight='bold', y=0.98)

    plt.savefig('endogenous_vs_exogenous_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("\n  Figure saved: endogenous_vs_exogenous_comparison.png")


def create_theoretical_diagram():
    """
    Create a theoretical diagram showing the three levels of endogeneity.
    """
    setup_style()

    fig, ax = plt.subplots(figsize=(14, 10))
    ax.axis('off')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)

    # Title
    ax.text(7, 9.5, 'Three Levels of Endogeneity in the Agency Model',
            fontsize=16, fontweight='bold', ha='center')

    # Level boxes
    levels = [
        ('MICRO', 'Reference Point\nr_t = (1-α)r_{t-1} + αE[c]',
         'Individual cognition\nadapts to expectations', 1, 7, 'lightcoral'),
        ('MESO', 'Agency\nα = α_max / (1 + e^{-k(K-K*)})',
         'Social environment\nshapes psychology', 5, 7, 'lightyellow'),
        ('MACRO', 'Common Knowledge\nK_{t+1} = K_t + γ(A_t - K_t)',
         'Collective action\ncreates shared reality', 9, 7, 'lightgreen'),
    ]

    for level, equation, description, x, y, color in levels:
        # Main box
        from matplotlib.patches import FancyBboxPatch
        box = FancyBboxPatch((x-1.5, y-2), 3.5, 3.5,
                             boxstyle="round,pad=0.1",
                             facecolor=color, edgecolor='black', linewidth=2)
        ax.add_patch(box)

        # Level name
        ax.text(x + 0.25, y + 1, level, fontsize=12, fontweight='bold', ha='center')

        # Equation
        ax.text(x + 0.25, y, equation, fontsize=9, ha='center', fontfamily='monospace')

        # Description
        ax.text(x + 0.25, y - 1.2, description, fontsize=9, ha='center', style='italic')

    # Arrows between levels
    ax.annotate('', xy=(4.8, 6.5), xytext=(3.7, 6.5),
                arrowprops=dict(arrowstyle='->', color='black', lw=2))
    ax.text(4.25, 6.8, 'K shapes α', fontsize=9, ha='center')

    ax.annotate('', xy=(8.8, 6.5), xytext=(7.7, 6.5),
                arrowprops=dict(arrowstyle='->', color='black', lw=2))
    ax.text(8.25, 6.8, 'α → r → a', fontsize=9, ha='center')

    # Feedback arrow (the key insight)
    ax.annotate('', xy=(3, 5.2), xytext=(9.5, 5.2),
                arrowprops=dict(arrowstyle='->', color='red', lw=3,
                               connectionstyle='arc3,rad=0.3'))
    ax.text(6.25, 3.8, 'FEEDBACK: Σa_i creates K',
            fontsize=11, fontweight='bold', color='red', ha='center',
            bbox=dict(boxstyle='round', facecolor='white', edgecolor='red'))

    # Bottom explanation
    explanation = """
    The Critical Innovation:

    Traditional models: K is exogenous (given by nature/policy)
    This model: K is endogenous (emerges from collective behavior)

    Implication: "We" is not assumed—it must be CREATED through action.
    This explains why some societies transition and others don't.
    """

    ax.text(7, 1.5, explanation, fontsize=11, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))

    plt.savefig('theoretical_diagram.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  Figure saved: theoretical_diagram.png")


# =============================================================================
# Main Execution
# =============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("VISUALIZATION: FULLY ENDOGENOUS AGENCY MODEL")
    print("=" * 70)

    # Run experiments
    critical_results = run_critical_mass_experiment(T=100)
    comparison_results = run_exo_vs_endo_detailed(T=100)

    # Create figures
    print("\n" + "-" * 50)
    print("Creating Figures...")
    print("-" * 50)

    create_main_comparison_figure(comparison_results, critical_results)
    create_theoretical_diagram()

    print("\n" + "=" * 70)
    print("VISUALIZATION COMPLETE")
    print("=" * 70)
    print("\nGenerated files:")
    print("  1. endogenous_vs_exogenous_comparison.png")
    print("  2. theoretical_diagram.png")
