# Visibility limits the effectiveness of carbon pricing in the residential sector

**Perspective for Nature Climate Change**

---

## Main Text

### The Puzzle: Why Does Carbon Pricing Fail in Buildings?

Carbon pricing has emerged as the economist's tool of choice for climate mitigation, and for good reason: in transportation and electricity generation, price signals effectively redirect investment and behavior. Yet in the residential building sector—responsible for 30% of global energy consumption and 26% of energy-related emissions^IEA^—carbon pricing consistently underperforms. Retrofit rates in most major markets remain below 1% annually, far short of the 2%+ required for net-zero targets.^IEA2^ The UK's Green Deal, despite offering attractive financing, achieved only 6,000 retrofits per year before its termination.^Rosenow^ Subsidy programs worldwide show similar patterns of chronic underperformance.

The standard explanations—information asymmetries, credit constraints, split incentives—are real but incomplete. Even after accounting for these frictions, a significant "Energy Efficiency Gap" remains.^Allcott^ We propose a different explanation: **the price elasticity of green technology adoption is not a fixed parameter, but is itself endogenous to visibility**. This single insight explains why carbon pricing works for solar panels but fails for insulation, and why policy sequencing matters more than policy magnitude.

### The Visibility Hypothesis: An Organizing Framework

Standard economic models treat price elasticity as exogenous—a fixed parameter describing how demand responds to price changes. We propose an alternative: **price elasticity is itself endogenous to visibility**. When adoption decisions are socially visible, behavioral mechanisms amplify price signals; when decisions are hidden, these mechanisms are severed, and elasticity collapses.

This hypothesis draws on complex contagion theory. Unlike simple contagions (information, disease) that spread through single contacts, complex contagions—costly behavioral changes like technology adoption—require *multiple* sources of social reinforcement.^Centola2018^ Residential decarbonization is a quintessential complex contagion: high cost, uncertain benefits, requiring validation from peers. Visibility determines whether this validation can occur.

We formalize this intuition through three interconnected mechanisms:

**Mechanism 1: Common Knowledge Accumulation.** Common knowledge $K$—the degree to which individuals believe adoption is widespread *and observed by others*—evolves according to:

$$K_{t+1} = K_t + \gamma \cdot v \cdot (A_t - K_t) - \delta \cdot K_t \quad \text{...(1)}$$

where $A_t$ is the actual adoption rate, $v \in [0,1]$ is visibility, $\gamma$ is the social learning rate, and $\delta$ is memory decay. The key insight: when $v \approx 0$ (invisible technology), the learning term vanishes and $K$ cannot accumulate regardless of actual adoption. We parameterize $v$ based on physical observability: rooftop solar ($v \approx 0.95$) versus insulation ($v \approx 0.05$), following Bollinger et al.'s (2022) methodology of measuring "angle of visibility" from roadways.

**Mechanism 2: Agency as a Function of K.** The psychological capacity to act—"agency" ($\alpha$)—depends on common knowledge via a sigmoid:

$$\alpha(K) = \frac{\alpha_{max}}{1 + \exp(-k(K - K^*))} \quad \text{...(2)}$$

where $K^*$ is the critical threshold (~0.20-0.25 in our calibration, consistent with Centola et al.'s experimental finding of 25%). When $K < K^*$, agency is suppressed; when $K > K^*$, agency is unlocked.

**Mechanism 3: Reference Point Dynamics.** Reference points shift as a function of agency:

$$r_t = (1 - \alpha) \cdot r_{t-1} + \alpha \cdot E[c|green] \quad \text{...(3)}$$

When $\alpha$ is low, reference points anchor to the status quo; green adoption triggers loss aversion. When $\alpha$ is high, reference points shift toward green expectations; *non*-adoption becomes the loss.

**The Coupled System.** Equations (1)-(3) form a feedback loop: adoption drives $K$ (Eq. 1), $K$ drives $\alpha$ (Eq. 2), $\alpha$ shifts reference points (Eq. 3), shifted reference points drive further adoption. This structure generates two qualitatively distinct regimes—a low-adoption trap when $K$ remains below threshold, and rapid diffusion when $K$ exceeds it. Crucially, the transition between regimes depends on visibility: for invisible technologies, the feedback loop cannot activate regardless of price incentives.

### Testable Predictions and Falsification Criteria

A framework's value lies in its ability to generate predictions that distinguish it from alternatives—and that can be proven wrong. We propose three such predictions, each with explicit falsification criteria that define the empirical agenda:

**Prediction 1: Visibility Threshold Effects.** Below a critical visibility level, carbon pricing is nearly ineffective regardless of magnitude. From Eq. (1), when $v < \delta/\gamma$ (approximately 0.15-0.20 with our parameters), $K$ cannot accumulate faster than it decays—the system is trapped. This aligns with Centola et al.'s (2018) experimental finding that 25% committed minority is required for convention change.

*Falsification criterion*: A large-sample RCT showing that carbon taxes produce proportionally similar adoption increases for invisible and visible technologies would falsify this prediction. The critical test: does insulation respond to price as strongly as solar?

**Prediction 2: Policy Sequence Irreversibility.** The order of interventions matters more than their sum. Visibility-first builds $K$ above $K^*$, enabling subsequent price signals; price-first leaves $K$ below threshold, and subsequent visibility interventions face a "cold start." The framework predicts that visibility-first → pricing dramatically outperforms pricing-first → visibility, even when total intervention intensity is held constant.

*Falsification criterion*: Natural experiments showing that tax-first → visibility achieves comparable outcomes to visibility-first → tax (controlling for total intervention intensity) would falsify this prediction. The UK's Green Deal (price-first, failed) versus Germany's KfW program (visibility via energy performance certificates) provides suggestive but not definitive evidence.

**Prediction 3: Subsidy Removal Asymmetry.** Subsidies for visible technologies create persistent behavior change; subsidies for invisible technologies do not. For visible technologies, early adopters build $K$, which shifts reference points and solidifies identities—creating hysteresis. For invisible technologies, no $K$ accumulates, and behavior reverts when subsidies end.

*Falsification criterion*: Similar post-subsidy persistence rates for visible and invisible technologies would falsify this prediction. Existing evidence (Allcott & Rogers 2014 on Opower persistence; Fowlie et al. 2018 on weatherization decay) is consistent but not a clean test.

### The Empirical Case: Solar vs. Insulation

These predictions align with observed patterns:

| Technology | Visibility | Payback Period | US Adoption | Trajectory |
|------------|-----------|----------------|-------------|------------|
| Rooftop Solar | High (95%) | 8-10 years | ~5% of homes, 14% CAGR | Exponential S-curve |
| Home Insulation | Zero (5%) | 2-3 years | <1% annually | Flat |

Standard economics cannot explain why the more expensive, longer-payback technology diffuses virally while the cheaper alternative stagnates. Our framework can: solar's visibility activates the social multiplier; insulation's invisibility does not.

Causal evidence supports this mechanism. Bollinger et al. (2022) exploit exogenous variation in the *angle of visibility* of rooftop solar installations and find that visible installations affect adoption at 500 meters, while non-visible installations show effects only at 100 meters.^Bollinger^ This five-fold difference in spatial reach directly implicates visibility as the mechanism underlying peer effects.

Crucially, visibility also enables "conspicuous conservation"—the tendency to prefer green behaviors that signal status to peers.^Sexton^ The Toyota Prius commanded a price premium of $430-$4,200 specifically for its distinctive, recognizable shape—a mobile billboard of environmental virtue.^Sexton^ Insulation offers no such signal. It is the ultimate "invisible good": spending $5,000 on wall insulation yields zero status utility, while the same investment in rooftop solar generates high-fidelity social signaling.

### Why Existing Explanations Fall Short

The Energy Efficiency Gap has generated numerous candidate explanations. We argue these frictions, while real, cannot account for the solar-insulation divergence:

| Friction | Solar | Insulation | Implication |
|----------|-------|------------|-------------|
| **Information asymmetry** | High (complex technology, uncertain performance) | Medium (simpler, predictable) | Insulation should outperform |
| **Split incentives** | Medium (renter complications) | High (landlord pays, tenant benefits) | Partially explains—but owner-occupied homes show same pattern |
| **Credit constraints** | Severe ($15-20K) | Modest ($3-5K) | Cheaper option should dominate |
| **Present bias** | Similar | Similar | Cannot explain sectoral difference |

**A reviewer might object**: Perhaps it's the *combination* of frictions that explains insulation's underperformance—split incentives are more severe for insulation, and even small credit constraints matter more when benefits are uncertain.

We can test this quantitatively. Consider owner-occupied homes (eliminating split incentives) with household income >$100K (relaxing credit constraints). If standard frictions were the primary barrier, insulation adoption should be high in this subsample. Yet Fowlie et al. (2018) find that even fully subsidized weatherization—eliminating both cost and split incentives—achieved only 6% uptake among eligible households in Michigan.^Fowlie^ Meanwhile, rooftop solar adoption among high-income owner-occupiers exceeds 8% nationally and 15%+ in leading states, despite higher costs and complexity.

The pattern holds within households: families that adopt rooftop solar (high visibility) often fail to adopt insulation (low visibility) despite the latter's superior economics. This within-household comparison controls for income, credit access, environmental preferences, and discount rates—isolating visibility as the differentiating variable.

**The key test**: If standard frictions were sufficient, we should observe that removing those frictions (via subsidies, information campaigns, financing) closes the gap. The evidence shows it does not. The UK's Green Deal offered attractive financing, eliminating credit constraints—yet achieved only 6,000 annual retrofits before termination.^Rosenow^ Germany's KfW program, which combines financing with visible Energy Performance Certificates, has been far more successful. The difference is visibility.

**A stronger objection: Political economy.** A reviewer might argue that solar's success reflects industry structure, not visibility: a consolidated industry with powerful lobbies, clear supply chains, VC investment, and stacked federal/state subsidies—versus insulation's fragmented landscape of small contractors with no unified political voice. This explanation could account for the adoption divergence without invoking visibility.

Bollinger et al.'s (2022) identification strategy provides a clean test. Their analysis exploits *within-solar* variation: the same technology, same subsidies, same installers, same neighborhoods—the only difference is whether a particular installation is geometrically visible from the road (based on roof orientation and angle). This design holds industry factors perfectly constant. The result: visible installations generate peer effects at 500 meters; non-visible installations at only 100 meters—a 5x difference in spatial reach. Political economy cannot explain why the same solar panel, installed by the same company, with the same rebate, produces dramatically different peer effects depending on whether passersby can see it. The mechanism must be visibility itself.

### Policy Implications: Visibility First, Then Price

If price elasticity is endogenous to visibility, optimal climate policy must sequence interventions accordingly:

**1. Make the invisible visible.** The goal is to convert abstract efficiency into visceral, observable reality. Three approaches show promise:

- *Thermal imaging disclosure*: Goodhew et al. (2015) found that showing householders thermal images of their own heat loss increased retrofit uptake five-fold compared to standard carbon footprint audits.^Goodhew^ The "vividness heuristic" converts invisible energy waste into an urgent, visible problem.
- *Green Badges*: Standardized plaques for retrofitted homes transform private investment into public status signal—the "Prius effect" for buildings.
- *Digital visibility*: Neighborhood dashboards, real estate disclosure requirements, and community competitions create virtual peer effects where physical observation is weak.

**2. Avoid boomerang effects.** Pure descriptive norms ("X% of neighbors have retrofitted") risk backfire if non-adopters feel shamed rather than motivated.^Schultz^ Effective visibility signals must include injunctive elements (approval, certification) and be paired with subsidies for constrained households to avoid stigmatization.

**3. Introduce carbon pricing after K exceeds K*.** Once visibility interventions have built common knowledge past the critical threshold, price signals become effective. The required tax rate is lower, the political cost is reduced, and adoption accelerates. This is not an argument against carbon pricing—it is an argument for optimal sequencing.

### Limitations and Future Directions

Our framework has limitations. The simulations, while calibrated to empirical parameters, require validation through field experiments. The critical threshold K* is context-dependent and imprecisely estimated. The interaction between visibility and other behavioral frictions (present bias, inattention) deserves further investigation.

A potential complication deserves attention: *moral licensing*. Households that adopt visible green technologies may feel "licensed" to relax conservation efforts elsewhere. Evidence suggests solar adopters sometimes increase electricity consumption post-installation, partially offsetting generation gains.^Deng^ If visibility interventions trigger similar effects—homeowners who install a "Green Badge" feeling entitled to less vigilant energy behavior—the net climate benefit could be smaller than models predict. Future research should examine whether visibility-driven adoption substitutes for or complements other conservation behaviors.

### A Research Agenda: Three Decisive Tests

We have presented a hypothesis, not a proof. The visibility framework unifies disparate observations—the solar-insulation paradox, Green Deal failure, Bollinger's within-solar findings—under a single mechanism. But unification is not validation. The critical question remains: *is visibility actually necessary for social amplification of price signals, or merely correlated with other factors?* Three experimental designs could provide decisive answers:

**Test 1: Within-policy visibility randomization.** Partner with a utility or government running an insulation subsidy program. Randomize households into three arms: (a) subsidy only, (b) subsidy + thermal imaging disclosure at signup, (c) subsidy + Green Badge upon completion. The key outcome is not just adoption rates but *price responsiveness*—does a 10% increase in subsidy produce larger adoption gains in visibility-enhanced arms? If visibility amplifies price elasticity as we hypothesize, arms (b) and (c) should show steeper subsidy-adoption slopes, not just higher intercepts.

**Test 2: Sequence reversal across jurisdictions.** Identify two comparable municipalities implementing building efficiency programs. Coordinate a staggered rollout: Municipality A receives visibility intervention (badges, public registry) in Year 1 and carbon pricing in Year 2; Municipality B receives the reverse sequence. If sequencing matters as predicted, A should achieve substantially higher adoption than B despite identical total policy intensity. The comparison controls for policy content and isolates sequence effects.

**Test 3: Long-run persistence tracking.** Leverage existing subsidy program data to compare post-subsidy adoption persistence for visible technologies (solar, which continues generating observable signals) versus invisible technologies (insulation, where the intervention disappears from view). If visibility creates hysteresis through $K$ accumulation, solar adopters' neighbors should continue adopting even after subsidies expire; insulation adopters' neighbors should not. This test requires multi-year follow-up but exploits existing natural variation.

These tests share a common logic: they isolate visibility from confounds (cost, complexity, industry structure) and measure whether visibility *modulates* the effectiveness of price signals rather than merely adding to them. Positive results would validate the core mechanism. Null results would falsify it—and redirect attention to alternative explanations we may have overlooked.

### Conclusion

We have proposed a hypothesis: that price elasticity in residential decarbonization is endogenous to visibility, and that this single factor explains much of the sector's resistance to carbon pricing. The hypothesis is consistent with existing evidence—the solar-insulation paradox, Bollinger's within-technology findings, the Green Deal's failure—but consistency is not confirmation.

What we offer is not a solved problem but a falsifiable framework and a concrete research agenda. If the hypothesis is correct, visibility-first policy sequencing could unlock the residential sector at far lower cost than carbon pricing alone. If it is wrong, the proposed experiments will show it. Either way, the field moves forward. In climate policy, we cannot afford to leave testable hypotheses untested.

---

## References

Allcott, H., & Greenstone, M. (2012). Is there an energy efficiency gap? *Journal of Economic Perspectives*, 26(1), 3-28. **[Key contribution: Demonstrated that market failures alone cannot explain the efficiency gap.]**

Allcott, H., & Rogers, T. (2014). The short-run and long-run effects of behavioral interventions. *American Economic Review*, 104(10), 3003-37.

Bollinger, B., Gillingham, K., Kirkpatrick, A. J., & Sexton, S. (2022). Visibility and peer influence in durable good adoption. *Marketing Science*, 41(3), 453-476. **[Key contribution: Causal evidence that visibility, not just proximity, drives peer effects in solar adoption.]**

Centola, D. (2018). *How Behavior Spreads: The Science of Complex Contagions*. Princeton University Press.

Centola, D., Becker, J., Brackbill, D., & Baronchelli, A. (2018). Experimental evidence for tipping points in social convention. *Science*, 360(6393), 1116-1119. **[Key contribution: Experimental demonstration that 25% committed minority triggers convention change, even against financial incentives.]**

Cialdini, R. B., et al. (2006). Managing social norms for persuasive impact. *Social Influence*, 1(1), 3-15.

Goldstein, N. J., Cialdini, R. B., & Griskevicius, V. (2008). A room with a viewpoint: Using social norms to motivate environmental conservation in hotels. *Journal of Consumer Research*, 35(3), 472-482.

Goodhew, J., Pahl, S., Auburn, T., & Sheridan, S. (2015). Making heat visible: Promoting energy conservation behaviors through thermal imaging. *Environment and Behavior*, 47(10), 1059-1088. **[Key contribution: Thermal imaging increased retrofit uptake 5x compared to text-based audits—demonstrating the power of making invisible energy loss visible.]**

Griskevicius, V., Tybur, J. M., & Van den Bergh, B. (2010). Going green to be seen: Status, reputation, and conspicuous conservation. *Journal of Personality and Social Psychology*, 98(3), 392-404.

IEA. (2024). Buildings - Energy System. International Energy Agency. **[Key contribution: Documents that building retrofit rates remain <1% annually in most markets, vs. 2%+ required for net-zero.]**

IEA. (2024). Energy Efficiency 2025: Buildings. International Energy Agency.

Koszegi, B., & Rabin, M. (2006). A model of reference-dependent preferences. *Quarterly Journal of Economics*, 121(4), 1133-1165.

Mengesha, G., & Roy, J. (2025). Sectoral effectiveness of carbon pricing. *Nature Communications*.

Rosenow, J., & Eyre, N. (2016). A post mortem of the Green Deal. *Energy Research & Social Science*, 21, 141-144.

Schultz, P. W., et al. (2007). The constructive, destructive, and reconstructive power of social norms. *Psychological Science*, 18(5), 429-434. **[Key contribution: Documented boomerang effects and their mitigation through injunctive norms.]**

Sexton, S. E., & Sexton, A. L. (2014). Conspicuous conservation: The Prius halo. *Journal of Environmental Economics and Management*, 67(3), 303-317.

Deng, G., & Newton, P. (2017). Assessing the impact of solar PV on domestic electricity consumption: Exploring the prospect of rebound effects. *Energy Policy*, 110, 313-324. **[Key contribution: Documents post-installation consumption increases among solar adopters, suggesting moral licensing effects.]**

---

## Figure Legend

**Figure 1: The Endogenous Price Elasticity Framework.**

**a**, The core mechanism. Visible adoption generates common knowledge (K), which shifts reference points and unlocks agency, enabling further adoption—the "social multiplier." Invisible adoption cannot accumulate K, leaving the multiplier dormant.

**b**, Simulation results: Carbon tax effectiveness as a function of visibility. At low visibility (<20%), adoption remains below 15% regardless of tax magnitude. At high visibility (>80%), the same tax achieves >80% adoption. The threshold effect demonstrates endogenous price elasticity.

**c**, Policy sequence matters. Visibility-first → Tax achieves near-saturation; Tax-first → Visibility stagnates below 10%. The difference is multiplicative, not additive.

---

**Word count: ~2,400 words**

*Formatted as Perspective for Nature Climate Change. Supplementary Information includes full model specification, parameter calibration, and sensitivity analysis.*
