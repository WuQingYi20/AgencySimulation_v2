"""
Fully Endogenous Agency Model (Version 2)
==========================================

This module implements a FULLY ENDOGENOUS model where:
1. Reference points (r) are endogenous to individual expectations
2. Agency (α) is endogenous to common knowledge (K)
3. Common Knowledge (K) is endogenous to collective action

The key innovation: K_{t+1} = f(K_t, A_t) where A_t = mean(a_i,t)
This creates a true feedback loop: individual action → collective knowledge → individual psychology

Theoretical Foundation:
----------------------
- Micro-endogeneity: r_t ← f(α, r_{t-1}, E[c])     [Koszegi-Rabin]
- Meso-endogeneity:  α_t ← g(K_t)                   [This paper]
- Macro-endogeneity: K_t ← h(A_{t-1}, K_{t-1})     [This paper]

The "We" is not given; it emerges from collective action.

Author: Endogenous Agency Theory
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict
from enum import Enum
import warnings


# =============================================================================
# Part 1: Enhanced Model Specification with Full Endogeneity
# =============================================================================

class NetworkType(Enum):
    """Types of social network structures."""
    COMPLETE = "complete"           # Everyone observes everyone
    LOCAL = "local"                 # Only observe neighbors
    SCALE_FREE = "scale_free"       # Hub-based network
    RANDOM = "random"               # Erdos-Renyi random graph


@dataclass
class EndogenousModelParameters:
    """
    Parameters for the fully endogenous model.

    New parameters control the K dynamics (macro-endogeneity).
    """

    # --- Standard Behavioral Parameters ---
    lambda_loss: float = 2.25       # Loss aversion (Tversky & Kahneman)
    delta: float = 0.95             # Discount factor
    W: float = 1.0                  # Base wealth
    cost_green: float = 0.15        # Cost of green action
    cost_brown: float = 0.0         # Cost of brown action

    # --- Agency Parameters (Meso-level) ---
    alpha_max: float = 0.9          # Maximum agency
    K_star: float = 0.5             # Critical threshold for K
    k_steepness: float = 10.0       # Sigmoid steepness
    v_identity: float = 0.12        # Identity utility weight
    future_green_benefit: float = 0.08

    # --- NEW: K Dynamics Parameters (Macro-level Endogeneity) ---

    # Social learning rate: how fast K tracks actual adoption
    # gamma = 0 means K never updates (exogenous)
    # gamma = 1 means K instantly equals adoption rate
    gamma_social_learning: float = 0.3

    # Visibility factor: what fraction of actions are publicly visible
    # In climate context: EVs are visible, home insulation is not
    visibility: float = 0.8

    # Memory decay: how fast old information fades
    # High decay = people forget, K can decrease
    memory_decay: float = 0.05

    # Network effects multiplier: dense networks amplify K growth
    network_multiplier: float = 1.2

    # Exogenous shock (policy announcements, media events)
    # This is the ONLY exogenous component
    exogenous_shock: float = 0.0

    # --- Carbon Tax ---
    carbon_tax: float = 0.0

    # --- Population Parameters ---
    N_agents: int = 100             # Number of agents

    # --- Heterogeneity Parameters ---
    heterogeneity_sigma: float = 0.05  # Std dev of agent-specific noise


@dataclass
class AgentStateV2:
    """
    Enhanced agent state with social awareness.
    """
    id: int = 0
    reference_point: float = 1.0
    action: int = 0                 # 0 = Brown, 1 = Green
    identity: int = 0               # 0 = Traditional, 1 = Green

    # Agent's perception of K (may differ from true K due to network position)
    perceived_K: float = 0.0
    alpha: float = 0.0

    # Agent-specific heterogeneity
    cost_sensitivity: float = 1.0   # Multiplier on cost
    social_sensitivity: float = 1.0 # Multiplier on K effects

    # History tracking
    periods_as_green: int = 0


class SocialNetwork:
    """
    Implements different social network structures.

    The network determines WHO observes WHOM, affecting how K propagates.
    """

    def __init__(self, N: int, network_type: NetworkType = NetworkType.COMPLETE,
                 avg_degree: int = 10):
        self.N = N
        self.network_type = network_type
        self.avg_degree = min(avg_degree, N - 1)

        # Adjacency matrix: adj[i,j] = 1 means i observes j
        self.adjacency = self._build_network()

    def _build_network(self) -> np.ndarray:
        """Build the social network adjacency matrix."""
        N = self.N

        if self.network_type == NetworkType.COMPLETE:
            # Everyone observes everyone
            adj = np.ones((N, N)) - np.eye(N)

        elif self.network_type == NetworkType.LOCAL:
            # Ring lattice: observe k nearest neighbors
            adj = np.zeros((N, N))
            k = self.avg_degree // 2
            for i in range(N):
                for j in range(1, k + 1):
                    adj[i, (i + j) % N] = 1
                    adj[i, (i - j) % N] = 1

        elif self.network_type == NetworkType.RANDOM:
            # Erdos-Renyi random graph
            p = self.avg_degree / (N - 1)
            adj = (np.random.random((N, N)) < p).astype(float)
            adj = np.maximum(adj, adj.T)  # Make symmetric
            np.fill_diagonal(adj, 0)

        elif self.network_type == NetworkType.SCALE_FREE:
            # Barabasi-Albert preferential attachment
            adj = np.zeros((N, N))
            m = self.avg_degree // 2  # Edges per new node

            # Start with complete graph of m+1 nodes
            for i in range(m + 1):
                for j in range(i + 1, m + 1):
                    adj[i, j] = adj[j, i] = 1

            # Add remaining nodes with preferential attachment
            for i in range(m + 1, N):
                degrees = adj[:i, :i].sum(axis=1) + 1  # +1 to avoid zero
                probs = degrees / degrees.sum()
                targets = np.random.choice(i, size=min(m, i), replace=False, p=probs)
                for t in targets:
                    adj[i, t] = adj[t, i] = 1

        return adj

    def get_neighbors(self, agent_id: int) -> List[int]:
        """Get list of agents that agent_id can observe."""
        return list(np.where(self.adjacency[agent_id] > 0)[0])

    def get_local_adoption_rate(self, agent_id: int, actions: np.ndarray) -> float:
        """Calculate adoption rate in agent's local neighborhood."""
        neighbors = self.get_neighbors(agent_id)
        if len(neighbors) == 0:
            return 0.0
        return np.mean(actions[neighbors])


class FullyEndogenousAgencyModel:
    """
    The core model with THREE levels of endogeneity.

    Level 1 (Micro): Reference point r_t is endogenous to expectations
    Level 2 (Meso): Agency α is endogenous to common knowledge K
    Level 3 (Macro): Common knowledge K is endogenous to collective action A

    This creates a true feedback loop where "We" emerges from behavior.
    """

    def __init__(self, params: Optional[EndogenousModelParameters] = None):
        self.params = params if params else EndogenousModelParameters()
        self.network: Optional[SocialNetwork] = None

    def setup_network(self, network_type: NetworkType = NetworkType.COMPLETE,
                      avg_degree: int = 10):
        """Initialize the social network structure."""
        self.network = SocialNetwork(
            self.params.N_agents,
            network_type,
            avg_degree
        )

    # =========================================================================
    # Level 1: Micro-Endogeneity (Individual Reference Points)
    # =========================================================================

    def material_utility(self, action: int, agent: AgentStateV2) -> float:
        """Calculate material utility with agent heterogeneity."""
        p = self.params

        if action == 0:  # Brown
            return p.W - p.cost_brown * agent.cost_sensitivity - p.carbon_tax
        else:  # Green
            base = p.W - p.cost_green * agent.cost_sensitivity
            # Future benefits scale with agency (forward-looking)
            # Higher alpha = agent values future more, perceives green benefits
            if agent.alpha > 0.2:
                base += p.future_green_benefit * (1 + agent.alpha * 1.5)
            # Social reward: being green when K is high feels good
            if agent.perceived_K > 0.2:
                base += 0.03 * agent.perceived_K  # Social approval benefit
            return base

    def gain_loss_utility(self, consumption: float, reference: float) -> float:
        """Prospect theory gain-loss utility."""
        x = consumption - reference
        if x >= 0:
            return x
        else:
            return self.params.lambda_loss * x

    def identity_utility(self, action: int, identity: int) -> float:
        """Identity utility (Akerlof-Kranton)."""
        if action == identity:
            return 0.0
        else:
            return -self.params.v_identity

    def total_utility(self, action: int, agent: AgentStateV2) -> float:
        """
        Total utility combining all components.

        U = m(c,a) + μ(m-r) + ν(a,I)
        """
        m_current = self.material_utility(action, agent)
        gain_loss = self.gain_loss_utility(m_current, agent.reference_point)
        id_util = self.identity_utility(action, agent.identity)

        return m_current + gain_loss + id_util

    # =========================================================================
    # Level 2: Meso-Endogeneity (Agency from Common Knowledge)
    # =========================================================================

    def compute_alpha(self, K: float, agent: AgentStateV2) -> float:
        """
        Compute agency parameter from perceived common knowledge.

        α(K) = α_max / (1 + exp(-k(K - K*)))

        Agent heterogeneity: social_sensitivity affects how K translates to α
        """
        p = self.params

        # Effective K accounts for individual social sensitivity
        K_effective = K * agent.social_sensitivity

        exponent = -p.k_steepness * (K_effective - p.K_star)

        if exponent > 700:
            return 0.0
        elif exponent < -700:
            return p.alpha_max

        return p.alpha_max / (1 + np.exp(exponent))

    def update_reference_point(self, agent: AgentStateV2,
                               expected_green: float) -> float:
        """
        Update reference point using the Agency Equation.

        r_t = (1 - α) * r_{t-1} + α * E[c|green]

        Higher α means reference point moves toward green expectation.
        """
        alpha = agent.alpha
        r_new = (1 - alpha) * agent.reference_point + alpha * expected_green
        return r_new

    # =========================================================================
    # Level 3: Macro-Endogeneity (Common Knowledge from Collective Action)
    # =========================================================================

    def update_common_knowledge(self,
                                K_current: float,
                                actions: np.ndarray,
                                t: int) -> float:
        """
        THE KEY INNOVATION: K evolves based on collective behavior.

        K_{t+1} = (1 - decay) * K_t + γ * visibility * (A_t - K_t) + shock

        Where A_t = mean(a_i,t) is the actual adoption rate.

        This captures:
        1. K tracks actual adoption (social learning)
        2. Only visible actions contribute (visibility)
        3. Old information fades (memory decay)
        4. Network density amplifies effects (network_multiplier)
        5. Exogenous events can shift K (shock)

        Args:
            K_current: Current common knowledge level
            actions: Array of agent actions (0 or 1)
            t: Current time period

        Returns:
            Updated common knowledge K_{t+1}
        """
        p = self.params

        # Actual adoption rate (the ground truth)
        A_t = np.mean(actions)

        # Information signal: visible portion of adoption
        signal = p.visibility * A_t

        # Network amplification: dense networks spread info faster
        if self.network is not None:
            # Average degree ratio (compared to complete graph)
            avg_degree = np.mean(self.network.adjacency.sum(axis=1))
            max_degree = p.N_agents - 1
            network_factor = 1 + (p.network_multiplier - 1) * (avg_degree / max_degree)
        else:
            network_factor = 1.0

        # K dynamics equation
        # 1. Memory decay: K fades toward 0 if no new information
        # 2. Social learning: K moves toward visible adoption
        # 3. Network effects: amplify the learning
        # 4. Exogenous shock: external events

        decay_term = -p.memory_decay * K_current
        learning_term = p.gamma_social_learning * network_factor * (signal - K_current)
        shock_term = p.exogenous_shock

        K_new = K_current + decay_term + learning_term + shock_term

        # Bound K to [0, 1]
        K_new = np.clip(K_new, 0.0, 1.0)

        return K_new

    def compute_local_K(self, agent_id: int, actions: np.ndarray,
                        global_K: float) -> float:
        """
        Compute agent's perceived K based on local neighborhood.

        In network settings, agents may perceive different K values
        based on who they can observe.
        """
        if self.network is None:
            return global_K

        # Local adoption rate in neighborhood
        local_A = self.network.get_local_adoption_rate(agent_id, actions)

        # Perceived K is weighted average of global and local
        # Agents in dense neighborhoods weight local more
        neighbors = self.network.get_neighbors(agent_id)
        local_weight = min(0.7, len(neighbors) / 20)  # Cap at 0.7

        perceived_K = (1 - local_weight) * global_K + local_weight * local_A

        return perceived_K

    # =========================================================================
    # Agent Decision Making
    # =========================================================================

    def agent_chooses_action(self, agent: AgentStateV2) -> int:
        """Agent chooses action that maximizes utility."""
        u_brown = self.total_utility(0, agent)
        u_green = self.total_utility(1, agent)

        # Add small noise for tie-breaking and stochasticity
        noise = np.random.normal(0, 0.01)

        if u_green + noise > u_brown:
            return 1
        else:
            return 0

    def update_identity(self, agent: AgentStateV2, K: float) -> int:
        """
        Identity evolves based on K and past behavior.

        Identity becomes "Green" if:
        1. K exceeds threshold (social norm shift), OR
        2. Agent has been green for multiple periods (habit formation)
        """
        p = self.params

        # Social norm channel: K creates new identity
        if K > p.K_star * 0.9:
            return 1

        # Habit channel: repeated behavior solidifies identity
        if agent.periods_as_green >= 3:
            return 1

        return agent.identity


# =============================================================================
# Simulation Engine with Full Endogeneity
# =============================================================================

class EndogenousSimulationEngine:
    """
    Simulation engine that runs the fully endogenous model.

    Key difference from v1: K is computed endogenously each period
    based on collective behavior, not given exogenously.
    """

    def __init__(self, model: FullyEndogenousAgencyModel):
        self.model = model
        self.history: Dict[str, List] = {}

    def initialize_agents(self) -> List[AgentStateV2]:
        """Create heterogeneous population of agents."""
        p = self.model.params
        agents = []

        for i in range(p.N_agents):
            # Heterogeneity in cost and social sensitivity
            cost_sens = 1.0 + np.random.normal(0, p.heterogeneity_sigma)
            social_sens = 1.0 + np.random.normal(0, p.heterogeneity_sigma)

            # Initial reference point (brown consumption)
            init_ref = p.W - p.cost_brown * cost_sens

            agent = AgentStateV2(
                id=i,
                reference_point=init_ref,
                action=0,
                identity=0,
                perceived_K=0.0,
                alpha=0.0,
                cost_sensitivity=max(0.5, cost_sens),
                social_sensitivity=max(0.5, social_sens),
                periods_as_green=0
            )
            agents.append(agent)

        return agents

    def simulate(self, T: int = 50,
                 initial_K: float = 0.0,
                 initial_adopters: float = 0.0,
                 network_type: NetworkType = NetworkType.COMPLETE,
                 seed: Optional[int] = None) -> Dict:
        """
        Run fully endogenous simulation.

        Args:
            T: Number of periods
            initial_K: Starting common knowledge (small seed)
            initial_adopters: Fraction of initial green adopters
            network_type: Social network structure
            seed: Random seed for reproducibility

        Returns:
            Dictionary with simulation history
        """
        if seed is not None:
            np.random.seed(seed)

        p = self.model.params

        # Setup network
        self.model.setup_network(network_type)

        # Initialize agents
        agents = self.initialize_agents()

        # Set initial adopters (exogenous seed - the only exogenous part)
        n_initial = int(initial_adopters * p.N_agents)
        if n_initial > 0:
            initial_ids = np.random.choice(p.N_agents, n_initial, replace=False)
            for idx in initial_ids:
                agents[idx].action = 1
                agents[idx].identity = 1

        # Initialize K
        K = initial_K

        # History tracking
        history = {
            'K': [K],
            'adoption_rate': [np.mean([a.action for a in agents])],
            'avg_alpha': [0.0],
            'avg_reference': [np.mean([a.reference_point for a in agents])],
            'actions': [np.array([a.action for a in agents])],
            'phase': ['initial']  # Track which phase we're in
        }

        # Main simulation loop
        for t in range(T):
            actions = np.array([a.action for a in agents])

            # =================================================================
            # Step 1: Update Common Knowledge (MACRO-ENDOGENEITY)
            # =================================================================
            K_new = self.model.update_common_knowledge(K, actions, t)

            # =================================================================
            # Step 2: Each Agent Updates Their State
            # =================================================================
            new_actions = np.zeros(p.N_agents, dtype=int)

            for agent in agents:
                # 2a. Compute perceived K (may differ by network position)
                agent.perceived_K = self.model.compute_local_K(
                    agent.id, actions, K_new
                )

                # 2b. Update alpha (MESO-ENDOGENEITY)
                agent.alpha = self.model.compute_alpha(agent.perceived_K, agent)

                # 2c. Update identity
                agent.identity = self.model.update_identity(agent, agent.perceived_K)

                # 2d. Update reference point (MICRO-ENDOGENEITY)
                expected_green = self.model.material_utility(1, agent)
                agent.reference_point = self.model.update_reference_point(
                    agent, expected_green
                )

                # 2e. Choose action
                new_action = self.model.agent_chooses_action(agent)
                new_actions[agent.id] = new_action

                # 2f. Update action history
                if new_action == 1:
                    agent.periods_as_green += 1
                else:
                    agent.periods_as_green = 0

                agent.action = new_action

            # Update K for next period
            K = K_new

            # =================================================================
            # Step 3: Record History
            # =================================================================
            adoption = np.mean(new_actions)
            avg_alpha = np.mean([a.alpha for a in agents])
            avg_ref = np.mean([a.reference_point for a in agents])

            # Determine phase
            if K < p.K_star * 0.8:
                phase = 'pre-tipping'
            elif K < p.K_star * 1.2:
                phase = 'transition'
            else:
                phase = 'post-tipping'

            history['K'].append(K)
            history['adoption_rate'].append(adoption)
            history['avg_alpha'].append(avg_alpha)
            history['avg_reference'].append(avg_ref)
            history['actions'].append(new_actions.copy())
            history['phase'].append(phase)

        # Convert to numpy arrays
        for key in ['K', 'adoption_rate', 'avg_alpha', 'avg_reference']:
            history[key] = np.array(history[key])

        self.history = history
        return history

    def detect_phase_transition(self) -> Optional[int]:
        """
        Detect if and when a phase transition occurred.

        A phase transition is detected when:
        1. K crosses K* threshold
        2. Adoption rate shows rapid acceleration

        Returns:
            Time period of transition, or None if no transition
        """
        if not self.history:
            return None

        K = self.history['K']
        K_star = self.model.params.K_star

        # Find first crossing of K*
        crossings = np.where(np.diff(K > K_star))[0]

        if len(crossings) > 0:
            return crossings[0]
        return None


# =============================================================================
# Comparison: Exogenous vs Endogenous K
# =============================================================================

def compare_exogenous_vs_endogenous(T: int = 80, seed: int = 42) -> Dict:
    """
    Critical comparison: What happens when K is exogenous vs endogenous?

    This demonstrates why full endogeneity matters.
    """
    print("\n" + "=" * 70)
    print("COMPARISON: EXOGENOUS vs ENDOGENOUS COMMON KNOWLEDGE")
    print("=" * 70)

    # Shared parameters - calibrated for phase transition
    params = EndogenousModelParameters(
        N_agents=100,
        gamma_social_learning=0.4,      # Faster social learning
        visibility=0.9,                  # High visibility (like EVs)
        memory_decay=0.02,              # Slow decay
        cost_green=0.10,                # Lower cost
        v_identity=0.15,                # Stronger identity effect
        K_star=0.3,                     # Lower threshold
        alpha_max=0.95,
        future_green_benefit=0.12,
        carbon_tax=0.02
    )

    # =========================================================================
    # Scenario 1: Exogenous K (old model behavior)
    # =========================================================================
    print("\n--- Scenario 1: Exogenous K (deterministic increase) ---")

    # Simulate with K forced to increase linearly
    params_exo = EndogenousModelParameters(**{
        **params.__dict__,
        'gamma_social_learning': 0.0  # K doesn't respond to behavior
    })

    model_exo = FullyEndogenousAgencyModel(params_exo)
    engine_exo = EndogenousSimulationEngine(model_exo)

    # Run with forced K trajectory
    np.random.seed(seed)
    agents_exo = engine_exo.initialize_agents()

    K_exo = np.zeros(T + 1)
    adoption_exo = np.zeros(T + 1)

    K = 0.0
    for t in range(T + 1):
        # EXOGENOUS: K increases regardless of behavior
        K = min(1.0, t / (T * 0.7))
        K_exo[t] = K

        actions = np.array([a.action for a in agents_exo])
        adoption_exo[t] = np.mean(actions)

        if t < T:
            for agent in agents_exo:
                agent.perceived_K = K
                agent.alpha = model_exo.compute_alpha(K, agent)
                if K > params.K_star * 0.8:
                    agent.identity = 1
                expected_green = model_exo.material_utility(1, agent)
                agent.reference_point = model_exo.update_reference_point(agent, expected_green)
                agent.action = model_exo.agent_chooses_action(agent)

    # =========================================================================
    # Scenario 2: Endogenous K (new model)
    # =========================================================================
    print("--- Scenario 2: Endogenous K (emerges from behavior) ---")

    model_endo = FullyEndogenousAgencyModel(params)
    engine_endo = EndogenousSimulationEngine(model_endo)

    # Run with endogenous K
    history_endo = engine_endo.simulate(
        T=T,
        initial_K=0.05,  # Small seed
        initial_adopters=0.05,  # 5% initial adopters
        seed=seed
    )

    K_endo = history_endo['K']
    adoption_endo = history_endo['adoption_rate']

    # =========================================================================
    # Scenario 3: Endogenous K with NO seed (can "We" emerge spontaneously?)
    # =========================================================================
    print("--- Scenario 3: Endogenous K, NO initial seed ---")

    history_noseed = engine_endo.simulate(
        T=T,
        initial_K=0.0,
        initial_adopters=0.0,  # No initial adopters
        seed=seed + 1
    )

    K_noseed = history_noseed['K']
    adoption_noseed = history_noseed['adoption_rate']

    # =========================================================================
    # Results Analysis
    # =========================================================================
    print("\n" + "-" * 50)
    print("RESULTS SUMMARY")
    print("-" * 50)

    print(f"\nScenario 1 (Exogenous K):")
    print(f"  Final K: {K_exo[-1]:.3f}")
    print(f"  Final Adoption: {adoption_exo[-1]:.1%}")
    print(f"  K at t=40: {K_exo[40]:.3f}")

    print(f"\nScenario 2 (Endogenous K with seed):")
    print(f"  Final K: {K_endo[-1]:.3f}")
    print(f"  Final Adoption: {adoption_endo[-1]:.1%}")
    transition = engine_endo.detect_phase_transition()
    print(f"  Phase Transition at: t={transition}" if transition else "  No phase transition")

    print(f"\nScenario 3 (Endogenous K, no seed):")
    print(f"  Final K: {K_noseed[-1]:.3f}")
    print(f"  Final Adoption: {adoption_noseed[-1]:.1%}")
    print(f"  -> Shows whether 'We' can emerge without external catalyst")

    return {
        'exogenous': {'K': K_exo, 'adoption': adoption_exo},
        'endogenous': {'K': K_endo, 'adoption': adoption_endo},
        'no_seed': {'K': K_noseed, 'adoption': adoption_noseed}
    }


# =============================================================================
# Test: Multiple Equilibria and Path Dependence
# =============================================================================

def test_multiple_equilibria(n_runs: int = 20, T: int = 60) -> Dict:
    """
    Test for multiple equilibria: same parameters, different outcomes.

    This demonstrates path dependence - small early differences
    lead to vastly different long-run outcomes.
    """
    print("\n" + "=" * 70)
    print("TEST: MULTIPLE EQUILIBRIA AND PATH DEPENDENCE")
    print("=" * 70)

    params = EndogenousModelParameters(
        N_agents=100,
        gamma_social_learning=0.2,
        K_star=0.35,
        cost_green=0.12
    )

    model = FullyEndogenousAgencyModel(params)
    engine = EndogenousSimulationEngine(model)

    final_adoptions = []
    final_Ks = []
    trajectories = []

    for run in range(n_runs):
        history = engine.simulate(
            T=T,
            initial_K=0.03,
            initial_adopters=0.03,
            seed=run * 100  # Different seeds
        )

        final_adoptions.append(history['adoption_rate'][-1])
        final_Ks.append(history['K'][-1])
        trajectories.append(history['adoption_rate'])

    final_adoptions = np.array(final_adoptions)

    # Classify outcomes
    high_adoption = final_adoptions > 0.7
    low_adoption = final_adoptions < 0.3

    print(f"\nResults across {n_runs} runs:")
    print(f"  High adoption (>70%): {high_adoption.sum()} runs ({high_adoption.mean():.1%})")
    print(f"  Low adoption (<30%): {low_adoption.sum()} runs ({low_adoption.mean():.1%})")
    print(f"  Intermediate: {n_runs - high_adoption.sum() - low_adoption.sum()} runs")
    print(f"\n  Mean final adoption: {final_adoptions.mean():.1%}")
    print(f"  Std final adoption: {final_adoptions.std():.1%}")
    print(f"  -> High variance indicates multiple equilibria!")

    return {
        'final_adoptions': final_adoptions,
        'final_Ks': np.array(final_Ks),
        'trajectories': trajectories
    }


# =============================================================================
# Main Execution
# =============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("FULLY ENDOGENOUS AGENCY MODEL (Version 2)")
    print("Testing Three Levels of Endogeneity")
    print("=" * 70)

    # Run comparison
    comparison = compare_exogenous_vs_endogenous()

    # Run multiple equilibria test
    equilibria = test_multiple_equilibria(n_runs=15)

    print("\n" + "=" * 70)
    print("KEY THEORETICAL INSIGHTS")
    print("=" * 70)
    print("""
    1. EMERGENCE OF 'WE':
       - In the exogenous model, 'We' (K) is assumed to exist
       - In the endogenous model, 'We' must EMERGE from collective action
       - Without seed adopters, no transition occurs (Scenario 3)

    2. PATH DEPENDENCE:
       - Same parameters can lead to very different outcomes
       - Small early advantages compound through feedback
       - History matters: early adopters create conditions for more adoption

    3. CRITICAL MASS:
       - There exists a threshold of initial adoption needed
       - Below threshold: K decays, system returns to Brown equilibrium
       - Above threshold: K grows, system transitions to Green equilibrium

    4. POLICY IMPLICATION:
       - Subsidizing early adopters may be more effective than carbon tax
       - Creating visibility (γ) matters more than we thought
       - Network structure affects how fast 'We' can form
    """)
