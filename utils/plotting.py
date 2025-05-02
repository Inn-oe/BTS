import matplotlib.pyplot as plt
import matplotlib.patheffects
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
import numpy as np

# Define a professional color palette
COLOR_PALETTE = [
    "#4e79a7", "#f28e2c", "#e15759", "#76b7b2", 
    "#59a14f", "#edc949", "#af7aa1", "#ff9da7", 
    "#9c755f", "#bab0ab"
]

# Question labels and response mappings with full descriptive text
question_mappings = {
    'BusinessSituationQ4': {
        'label': 'Business Situation in 4th Quarter',
        'responses': {1: "Good", 2: "Satisfactory", 3: "Bad"},
        'description': 'Assesses the general business conditions experienced during the 4th quarter'
    },
    'BusinessSituationQ1': {
        'label': 'Business Situation Expectation in 1st Quarter',
        'responses': {1: "Good", 2: "Satisfactory", 3: "Bad"},
        'description': 'Forecasts expected business conditions for the upcoming 1st quarter'
    },
    'FinancialSituationQ4': {
        'label': 'Financial Situation in 4th Quarter',
        'responses': {1: "Good", 2: "Satisfactory", 3: "Bad"},
        'description': 'Evaluates the financial health of the business during the 4th quarter'
    },
    'AccessToCreditQ4': {
        'label': 'Access to Credit in 4th Quarter',
        'responses': {1: "Easy", 2: "Normal", 3: "Difficult"},
        'description': 'Measures how easy or difficult it was to obtain credit during the 4th quarter'
    },
    'EstablishmentExperienceQ4vsQ3': {
        'label': 'Establishment Experience in Q4 vs Q3 (Volume of Orders)',
        'responses': {1: "Up", 2: "Unchanged", 3: "Down"},
        'description': 'Compares order volumes between the 3rd and 4th quarters'
    },
    'VolumeofDemandQ4vsQ3': {
        'label': 'Expectations on Volume of Demand Q4 vs Q3',
        'responses': {1: "Up", 2: "Unchanged", 3: "Down"},
        'description': 'Indicates whether demand increased, stayed the same, or decreased from Q3 to Q4'
    },
    'ProductionScheduleQ4': {
        'label': 'Total Order Books for Construction Sector in Q4',
        'responses': {1: "Above Normal", 2: "Adequate", 3: "Below Normal"},
        'description': 'Evaluates if order books were above normal, adequate, or below normal in Q4'
    },
    'EstablishmentExperienceQ4vsQ3withEmployment': {
        'label': 'Establishment Experience in Q4 vs Q3 (Employment)',
        'responses': {1: "Up", 2: "Unchanged", 3: "Down"},
        'description': 'Tracks employment changes between the 3rd and 4th quarters'
    },
    'Q1ChangeswithVolumeofDemand': {
        'label': '1st Quarter Expectations with Volume of Demand',
        'responses': {1: "Up", 2: "Unchanged", 3: "Down"},
        'description': 'Forecasts expected demand volume changes for the upcoming 1st quarter'
    },
    'ChangesQ1withemployment': {
        'label': '1st Quarter Expectations with Number of Employees',
        'responses': {1: "Up", 2: "Unchanged", 3: "Down"},
        'description': 'Predicts employment trends for the upcoming 1st quarter'
    }
}

def configure_plot_style():
    """Configure the global matplotlib style for better aesthetics"""
    plt.style.use('seaborn-v0_8-whitegrid')
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['font.size'] = 12  # Increased base font size for better readability
    plt.rcParams['axes.titlesize'] = 16  # Larger title
    plt.rcParams['axes.labelsize'] = 14  # Larger axis labels
    plt.rcParams['xtick.labelsize'] = 12  # Larger tick labels
    plt.rcParams['ytick.labelsize'] = 12
    plt.rcParams['legend.fontsize'] = 12  # Larger legend text
    plt.rcParams['figure.titlesize'] = 18
    plt.rcParams['figure.figsize'] = (12, 8)  # Larger figures
    plt.rcParams['axes.grid'] = True
    plt.rcParams['grid.alpha'] = 0.3
    plt.rcParams['legend.title_fontsize'] = 14  # Larger legend title

def create_plot(frame, all_data, selected_sector, selected_question, selected_plot_type, selected_numbering):
    """
    Create and render a plot based on the selected parameters
    
    Args:
        frame: The tkinter frame where the plot will be displayed
        all_data: The pandas DataFrame containing all the survey data
        selected_sector: The selected sector to filter data by
        selected_question: The selected question to analyze
        selected_plot_type: The type of plot to create
        selected_numbering: How to display the data (counts, percentages, means)
        
    Returns:
        None - The plot is rendered directly to the frame
    """
    # Clear existing plot
    for widget in frame.winfo_children():
        widget.destroy()
        
    value_to_key = {v['label']: k for k, v in question_mappings.items()}
    selected_question_key = value_to_key.get(selected_question, 'All')
    
    # Configure the global plot style
    configure_plot_style()
    
    if not all_data.empty:
        if selected_sector != "All":
            all_data = all_data[all_data['Sector'] == selected_sector]
            
        if selected_question_key != "All":
            question_data = question_mappings[selected_question_key]
            display_question = question_data['label']
            response_map = question_data['responses']
            
            # Handle All Sectors with a specific question
            if selected_sector == "All":
                fig, ax = plt.subplots(figsize=(12, 7))
                
                response_counts = all_data.groupby('Sector')[selected_question_key].value_counts(
                    normalize=(selected_numbering == "Percentages")).unstack(fill_value=0)
                
                if selected_numbering == "Percentages":
                    response_counts *= 100
                
                response_counts.rename(columns=response_map, inplace=True)
                
                if selected_plot_type == 'stacked_bar':
                    response_counts.plot(kind='bar', stacked=True, ax=ax, color=COLOR_PALETTE)
                else:
                    response_counts.plot(kind='bar', ax=ax, color=COLOR_PALETTE)
                
                # Add annotations to bars
                for container in ax.containers:
                    ax.bar_label(container,
                               labels=[f"{val:.1f}%" if selected_numbering == "Percentages" else f"{val:.0f}"
                                       for val in container.datavalues],
                               label_type='center',
                               fontweight='bold',
                               fontsize=9)
                
                ax.legend(title='Responses', labels=response_map.values(), 
                         bbox_to_anchor=(1.05, 1), loc='upper left',
                         frameon=True, facecolor='white', edgecolor='lightgray')
                
                ax.set_title(f'{display_question} Across Sectors', 
                            pad=20, fontweight='bold', color='#333333')
                ax.set_xlabel('Sectors', labelpad=15, fontweight='bold', color='#333333')
                ax.set_ylabel('Percentage' if selected_numbering == "Percentages" else 'Count', 
                             labelpad=15, fontweight='bold', color='#333333')
                
                plt.xticks(rotation=35, ha='right')
                plt.tight_layout()
                
            # Handle specific sector with a specific question
            else:
                series = all_data[selected_question_key]
                
                # Handle means calculation
                if selected_numbering == "Means":
                    data = series.dropna().astype(float)
                    mean_val = data.mean()
                    
                    fig, ax = plt.subplots(figsize=(10, 6))
                    bars = ax.bar(['Mean'], [mean_val], color=COLOR_PALETTE[0], width=0.6)
                    
                    # Add value label
                    ax.bar_label(bars, fmt='%.2f', fontweight='bold')
                    
                    ax.set_title(f'Mean of {display_question} in {selected_sector}', 
                                pad=15, fontweight='bold', color='#333333')
                    ax.set_ylabel('Mean Value', labelpad=15, fontweight='bold', color='#333333')
                    
                    # Add some styling
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    plt.tight_layout()
                
                # Handle counts and percentages
                else:
                    counts = series.value_counts(normalize=(selected_numbering == "Percentages"))
                    if selected_numbering == "Percentages":
                        counts *= 100
                    
                    counts = counts.rename(index=response_map)
                    
                    fig, ax = plt.subplots(figsize=(10, 6))
                    
                    # Bar chart
                    if selected_plot_type == 'bar':
                        bars = counts.plot(kind='bar', ax=ax, color=COLOR_PALETTE)
                        
                        # Add value labels
                        for container in ax.containers:
                            ax.bar_label(container,
                                      labels=[f"{val:.1f}%" if selected_numbering == "Percentages" else f"{val:.0f}"
                                              for val in container.datavalues],
                                      fontweight='bold')
                    
                    # Line chart
                    elif selected_plot_type == 'line':
                        counts.plot(kind='line', ax=ax, marker='o', linewidth=3, 
                                   color=COLOR_PALETTE[0], markersize=8)
                        
                        # Add value labels on the line
                        for i, val in enumerate(counts):
                            label = f"{val:.1f}%" if selected_numbering == "Percentages" else f"{val:.0f}"
                            ax.annotate(label, 
                                       (i, val), 
                                       textcoords="offset points",
                                       xytext=(0, 10), 
                                       ha='center',
                                       fontweight='bold')
                    
                    # Pie chart
                    elif selected_plot_type == 'pie':
                        # Use full descriptive response text for clearer understanding
                        # Create custom labels with values and descriptive text
                        labels = []
                        for response_num, count_val in zip(counts.index, counts):
                            if selected_numbering == "Percentages":
                                labels.append(f"{response_num} ({count_val:.1f}%)")
                            else:
                                labels.append(f"{response_num} ({count_val})")
                        
                        # Add description from question data to the title
                        description = question_data.get('description', '')
                        
                        wedges, texts, autotexts = ax.pie(
                            counts, 
                            labels=None,  # No labels directly on the pie
                            autopct='%1.1f%%', 
                            startangle=90,
                            colors=COLOR_PALETTE,
                            wedgeprops={'edgecolor': 'white', 'linewidth': 1.5}
                        )
                        
                        # Make percentage text more visible
                        for autotext in autotexts:
                            autotext.set_fontsize(14)  # Increased font size
                            autotext.set_fontweight('bold')
                            autotext.set_color('white')
                            # Add shadow effect for better visibility on all backgrounds
                            autotext.set_path_effects([plt.matplotlib.patheffects.withStroke(linewidth=3, foreground='black')])
                        
                        # Create a better legend with clearer labels
                        legend = ax.legend(
                            wedges, 
                            labels,
                            title=f"Responses for {display_question}",  # More descriptive title
                            loc="center left",
                            bbox_to_anchor=(1, 0, 0.5, 1),
                            frameon=True,
                            facecolor='white',
                            edgecolor='lightgray'
                        )
                        
                        # Make the legend title bolder and larger
                        plt.setp(legend.get_title(), fontweight='bold', fontsize=14)
                        
                        ax.set_title(f'{display_question} in {selected_sector}', 
                                    pad=15, fontweight='bold', color='#333333')
                    
                    # If not a pie chart, set common elements
                    if selected_plot_type != 'pie':
                        ax.set_title(f'{display_question} in {selected_sector}', 
                                    pad=15, fontweight='bold', color='#333333')
                        ax.set_xlabel('Responses', labelpad=15, fontweight='bold', color='#333333')
                        ax.set_ylabel('Percentage' if selected_numbering == "Percentages" else 'Count', 
                                     labelpad=15, fontweight='bold', color='#333333')
                        
                        # Remove top and right spines for cleaner look
                        ax.spines['top'].set_visible(False)
                        ax.spines['right'].set_visible(False)
                        
                        plt.xticks(rotation=0)
                    
                    plt.tight_layout()
        
        # Handle All Questions
        else:
            fig, ax = plt.subplots(figsize=(14, 8))
            
            bar_width = 0.8
            num_questions = len([q for q in question_mappings.keys() if q in all_data.columns])
            
            # Use a colormap for better color distribution
            colors = plt.cm.tab10(np.linspace(0, 1, num_questions))
            
            for i, (q_code, q_data) in enumerate(question_mappings.items()):
                if q_code in all_data.columns:
                    # Get response counts and map to human-readable values
                    counts = all_data[q_code].value_counts()
                    counts = counts.rename(index=q_data['responses'])
                    
                    # Plot each count as a separate group of bars
                    x = np.arange(len(counts))
                    bars = ax.bar(x + i*bar_width/num_questions, counts, 
                                 width=bar_width/num_questions, 
                                 label=q_data['label'], 
                                 alpha=0.8,
                                 color=colors[i % len(colors)])
                    
                    # Add count labels
                    for bar in bars:
                        height = bar.get_height()
                        ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                               f'{int(height)}', ha='center', va='bottom', 
                               fontsize=8, fontweight='bold')
            
            ax.set_title(f'All Questions in {selected_sector}', 
                        pad=20, fontweight='bold', color='#333333')
            ax.set_xlabel('Responses', labelpad=15, fontweight='bold', color='#333333')
            ax.set_ylabel('Count', labelpad=15, fontweight='bold', color='#333333')
            
            # Create a nice legend with two columns
            ax.legend(title="Questions", 
                     bbox_to_anchor=(1.05, 1), 
                     loc='upper left',
                     ncol=1,
                     frameon=True,
                     facecolor='white',
                     edgecolor='lightgray')
            
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
        
        # Render the plot
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        plt.close(fig)
    
    return None
