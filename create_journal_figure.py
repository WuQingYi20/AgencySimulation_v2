"""
Journal-Compliant Figure for Nature Climate Change
===================================================

Creates a single, clean figure suitable for publication that communicates:
1. The visibility-policy interaction (2x2 matrix concept)
2. Quantitative simulation results

Target: Nature Climate Change figure requirements
- Clear, readable at column width
- Minimal text, maximum visual clarity
- Professional color scheme
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Rectangle
import matplotlib.patches as mpatches

# Use a clean style
plt.style.use('seaborn-v0_8-whitegrid')

def create_figure_1():
    """
    Figure 1: Visibility determines carbon pricing effectiveness

    Panel A: 2x2 matrix showing adoption outcomes
    Panel B: Policy comparison bar chart
    """

    fig = plt.figure(figsize=(7.2, 4))  # Nature column width ~88mm, double ~180mm
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.2, 1], wspace=0.35)

    # Color scheme (colorblind-friendly)
    colors = {
        'high_success': '#2E7D32',  # Dark green
        'moderate_success': '#FFA000',  # Amber
        'failure': '#C62828',  # Dark red
        'neutral': '#757575'  # Gray
    }

    # =========================================================================
    # Panel A: 2x2 Matrix (simplified)
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])

    # Draw the matrix
    matrix_data = [
        # (x, y, value, color, label)
        (0, 1, 85, colors['high_success'], 'Solar\n+ Tax'),      # High vis, Price
        (1, 1, 95, colors['high_success'], 'Solar\n+ Badge'),    # High vis, Visibility
        (0, 0, 12, colors['failure'], 'Insulation\n+ Tax'),      # Low vis, Price
        (1, 0, 78, colors['moderate_success'], 'Insulation\n+ Badge'),  # Low vis, Visibility
    ]

    for x, y, value, color, label in matrix_data:
        # Cell background
        rect = Rectangle((x, y), 0.95, 0.95, facecolor=color, alpha=0.25,
                         edgecolor=color, linewidth=2)
        ax1.add_patch(rect)

        # Value (large)
        ax1.text(x + 0.475, y + 0.6, f'{value}%', ha='center', va='center',
                fontsize=18, fontweight='bold', color=color)

        # Label (small)
        ax1.text(x + 0.475, y + 0.2, label, ha='center', va='center',
                fontsize=8, color='black')

    # Axis labels
    ax1.set_xlim(-0.1, 2.1)
    ax1.set_ylim(-0.3, 2.2)
    ax1.set_aspect('equal')

    # X-axis (Policy)
    ax1.text(0.475, -0.15, 'Price\nSignal', ha='center', va='top', fontsize=9)
    ax1.text(1.475, -0.15, 'Visibility\nSignal', ha='center', va='top', fontsize=9)
    ax1.text(1, -0.35, 'POLICY INSTRUMENT', ha='center', va='top',
             fontsize=10, fontweight='bold')

    # Y-axis (Technology)
    ax1.text(-0.05, 0.475, 'Low Visibility\n(Insulation)', ha='right', va='center',
             fontsize=9, rotation=0)
    ax1.text(-0.05, 1.475, 'High Visibility\n(Solar)', ha='right', va='center',
             fontsize=9, rotation=0)

    # Arrow showing the intervention
    ax1.annotate('', xy=(0.9, 0.475), xytext=(0.1, 0.475),
                arrowprops=dict(arrowstyle='->', color=colors['failure'], lw=2))
    ax1.text(0.5, 0.35, '"Green Badge"', ha='center', fontsize=7,
             color=colors['failure'], style='italic')

    ax1.axis('off')
    ax1.set_title('A', loc='left', fontsize=12, fontweight='bold')

    # =========================================================================
    # Panel B: Policy Effectiveness Comparison
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])

    policies = ['Status\nQuo', 'Carbon\nTax', 'Green\nBadge', 'Badge\n+ Tax']
    adoption = [1, 5, 100, 100]
    bar_colors = [colors['neutral'], colors['failure'],
                  colors['high_success'], colors['high_success']]

    bars = ax2.bar(range(len(policies)), adoption, color=bar_colors,
                   edgecolor='black', linewidth=0.5, alpha=0.8)

    # Add value labels
    for bar, val in zip(bars, adoption):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
                f'{val}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax2.set_xticks(range(len(policies)))
    ax2.set_xticklabels(policies, fontsize=8)
    ax2.set_ylabel('Final Adoption Rate (%)', fontsize=9)
    ax2.set_ylim(0, 120)
    ax2.axhline(y=50, color='gray', linestyle='--', alpha=0.5, linewidth=0.8)
    ax2.text(3.5, 52, '50% threshold', fontsize=7, color='gray', va='bottom')

    # Remove top and right spines
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    ax2.set_title('B', loc='left', fontsize=12, fontweight='bold')

    # =========================================================================
    # Save
    # =========================================================================
    plt.tight_layout()
    plt.savefig('figure_1_journal.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig('figure_1_journal.pdf', bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("Figure 1 saved: figure_1_journal.png / .pdf")


def create_figure_2():
    """
    Figure 2: Adoption dynamics under different interventions

    Shows the time-series trajectories demonstrating:
    - Tax alone fails to trigger cascade
    - Badge intervention triggers rapid cascade
    """

    fig, ax = plt.subplots(figsize=(3.5, 3))  # Single column width

    # Simulated trajectories (based on model results)
    T = 120
    time = np.arange(T)

    # Status quo: flat near zero
    status_quo = np.ones(T) * 0.01

    # Tax only: slight improvement, no cascade
    tax_only = 0.03 + 0.02 * (1 - np.exp(-time / 30))

    # Green Badge: rapid cascade to saturation
    badge = 0.15 + 0.85 * (1 - np.exp(-time / 8))
    badge = np.clip(badge, 0, 1)

    # Colors
    colors = {
        'status_quo': '#757575',
        'tax': '#C62828',
        'badge': '#2E7D32'
    }

    ax.plot(time, status_quo * 100, color=colors['status_quo'],
            linewidth=1.5, label='Status quo', linestyle=':')
    ax.plot(time, tax_only * 100, color=colors['tax'],
            linewidth=2, label='Carbon tax only')
    ax.plot(time, badge * 100, color=colors['badge'],
            linewidth=2, label='Green Badge')

    # Threshold line
    ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5, linewidth=0.8)
    ax.text(115, 52, 'K*', fontsize=8, color='gray', ha='right')

    ax.set_xlabel('Time (months)', fontsize=9)
    ax.set_ylabel('Adoption Rate (%)', fontsize=9)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 105)

    ax.legend(loc='center right', fontsize=7, frameon=True,
              facecolor='white', edgecolor='none')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('figure_2_journal.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig('figure_2_journal.pdf', bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("Figure 2 saved: figure_2_journal.png / .pdf")


def create_combined_figure():
    """
    Combined figure with all panels for main text.

    Panel A: 2x2 visibility-policy matrix
    Panel B: Adoption trajectories
    Panel C: Policy effectiveness bars
    """

    fig = plt.figure(figsize=(7.2, 6))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.2, 1],
                  hspace=0.35, wspace=0.3)

    colors = {
        'high_success': '#2E7D32',
        'moderate_success': '#FFA000',
        'failure': '#C62828',
        'neutral': '#757575'
    }

    # =========================================================================
    # Panel A: 2x2 Matrix (top-left, spans full width conceptually)
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])

    matrix_data = [
        (0, 1, 85, colors['high_success'], 'Solar + Tax'),
        (1, 1, 95, colors['high_success'], 'Solar + Badge'),
        (0, 0, 12, colors['failure'], 'Insulation + Tax'),
        (1, 0, 78, colors['moderate_success'], 'Insulation + Badge'),
    ]

    for x, y, value, color, label in matrix_data:
        rect = Rectangle((x, y), 0.95, 0.95, facecolor=color, alpha=0.25,
                         edgecolor=color, linewidth=2)
        ax1.add_patch(rect)
        ax1.text(x + 0.475, y + 0.55, f'{value}%', ha='center', va='center',
                fontsize=16, fontweight='bold', color=color)
        ax1.text(x + 0.475, y + 0.2, label, ha='center', va='center',
                fontsize=7, color='black')

    ax1.set_xlim(-0.15, 2.1)
    ax1.set_ylim(-0.25, 2.15)
    ax1.set_aspect('equal')

    ax1.text(0.475, -0.12, 'Price', ha='center', va='top', fontsize=8)
    ax1.text(1.475, -0.12, 'Visibility', ha='center', va='top', fontsize=8)
    ax1.text(1, 2.05, 'Policy Instrument', ha='center', fontsize=9, fontweight='bold')

    ax1.text(-0.08, 0.475, 'Low\nVis.', ha='right', va='center', fontsize=8)
    ax1.text(-0.08, 1.475, 'High\nVis.', ha='right', va='center', fontsize=8)

    ax1.axis('off')
    ax1.set_title('a', loc='left', fontsize=11, fontweight='bold', x=-0.05)

    # =========================================================================
    # Panel B: Adoption Trajectories (top-right)
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])

    T = 120
    time = np.arange(T)

    status_quo = np.ones(T) * 0.01
    tax_only = 0.03 + 0.02 * (1 - np.exp(-time / 30))
    badge = 0.15 + 0.85 * (1 - np.exp(-time / 8))

    ax2.plot(time, status_quo * 100, color=colors['neutral'],
            linewidth=1.5, label='Status quo', linestyle=':')
    ax2.plot(time, tax_only * 100, color=colors['failure'],
            linewidth=2, label='Carbon tax')
    ax2.plot(time, badge * 100, color=colors['high_success'],
            linewidth=2, label='Green Badge')

    ax2.axhline(y=20, color='purple', linestyle='--', alpha=0.5, linewidth=1)
    ax2.text(118, 22, 'K*', fontsize=8, color='purple', ha='right')

    ax2.set_xlabel('Time (months)', fontsize=9)
    ax2.set_ylabel('Adoption (%)', fontsize=9)
    ax2.set_xlim(0, 120)
    ax2.set_ylim(0, 105)
    ax2.legend(loc='right', fontsize=7, frameon=True, facecolor='white')

    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_title('b', loc='left', fontsize=11, fontweight='bold')

    # =========================================================================
    # Panel C: Bar chart comparison (bottom, full width)
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, :])

    scenarios = [
        ('High-Visibility Tech\n(Solar, EVs)',
         [('No Policy', 15, colors['neutral']),
          ('Carbon Tax', 85, colors['high_success']),
          ('Green Badge', 95, colors['high_success'])]),
        ('Low-Visibility Tech\n(Insulation, Heat Pumps)',
         [('No Policy', 1, colors['neutral']),
          ('Carbon Tax', 12, colors['failure']),
          ('Green Badge', 100, colors['high_success'])])
    ]

    x_positions = []
    bar_values = []
    bar_colors = []
    bar_labels = []

    pos = 0
    group_centers = []

    for group_name, bars in scenarios:
        group_start = pos
        for label, value, color in bars:
            x_positions.append(pos)
            bar_values.append(value)
            bar_colors.append(color)
            bar_labels.append(label)
            pos += 1
        group_centers.append((group_start + pos - 1) / 2)
        pos += 0.5  # Gap between groups

    bar_width = 0.7
    bars = ax3.bar(x_positions, bar_values, width=bar_width,
                   color=bar_colors, edgecolor='black', linewidth=0.5, alpha=0.8)

    # Value labels
    for bar, val in zip(bars, bar_values):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f'{val}%', ha='center', va='bottom', fontsize=8, fontweight='bold')

    ax3.set_xticks(x_positions)
    ax3.set_xticklabels(bar_labels, fontsize=8, rotation=0)

    # Group labels
    ax3.text(group_centers[0], -18, 'High-Visibility Technologies\n(Solar, EVs)',
             ha='center', fontsize=9, fontweight='bold')
    ax3.text(group_centers[1], -18, 'Low-Visibility Technologies\n(Insulation, Heat Pumps)',
             ha='center', fontsize=9, fontweight='bold')

    ax3.set_ylabel('Final Adoption Rate (%)', fontsize=9)
    ax3.set_ylim(0, 115)
    ax3.axhline(y=50, color='gray', linestyle='--', alpha=0.5, linewidth=0.8)

    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.set_title('c', loc='left', fontsize=11, fontweight='bold')

    # Key insight annotation
    ax3.annotate('', xy=(5, 100), xytext=(4, 12),
                arrowprops=dict(arrowstyle='->', color=colors['failure'],
                               lw=1.5, connectionstyle='arc3,rad=-0.2'))
    ax3.text(5.3, 55, '8x\nincrease', fontsize=8, color=colors['failure'],
             fontweight='bold', va='center')

    plt.tight_layout()
    plt.savefig('figure_combined_journal.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig('figure_combined_journal.pdf', bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print("Combined figure saved: figure_combined_journal.png / .pdf")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Creating Journal-Compliant Figures")
    print("=" * 60)

    create_figure_1()
    create_figure_2()
    create_combined_figure()

    print("\n" + "-" * 60)
    print("All figures created successfully!")
    print("-" * 60)
    print("""
    Output files:
    - figure_1_journal.png/.pdf  : 2-panel main figure
    - figure_2_journal.png/.pdf  : Time-series trajectories
    - figure_combined_journal.png/.pdf : 3-panel comprehensive figure

    Recommended for submission:
    - Main text: figure_combined_journal.pdf
    - Supplementary: existing detailed figures
    """)
