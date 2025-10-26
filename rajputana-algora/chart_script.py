# Create a cleaner Algora Telegram Bot architecture flowchart
import plotly.graph_objects as go
import plotly.io as pio

fig = go.Figure()

# Define node positions with better spacing and vertical flow
nodes = {
    'start': {'x': 6, 'y': 12, 'text': 'User sends<br>message/command', 'color': '#4A90E2', 'shape': 'circle'},
    'bot': {'x': 6, 'y': 10.5, 'text': 'bot.py receives<br>message', 'color': '#4A90E2', 'shape': 'rect'},
    'gban_check': {'x': 6, 'y': 9, 'text': 'Is GBAN<br>user?', 'color': '#E74C3C', 'shape': 'diamond'},
    'ban_stop': {'x': 3, 'y': 7.5, 'text': 'Ban and<br>stop', 'color': '#E74C3C', 'shape': 'rect'},
    'route': {'x': 9, 'y': 7.5, 'text': 'Route to<br>modules', 'color': '#4A90E2', 'shape': 'rect'},
    
    # First row of modules
    'moderation': {'x': 2, 'y': 6, 'text': 'Moderation<br>ban, mute', 'color': '#27AE60', 'shape': 'rect'},
    'music': {'x': 4, 'y': 6, 'text': 'Music<br>play, pause', 'color': '#27AE60', 'shape': 'rect'},
    'antispam': {'x': 6, 'y': 6, 'text': 'Anti-Spam<br>flood check', 'color': '#E74C3C', 'shape': 'rect'},
    'nsfw': {'x': 8, 'y': 6, 'text': 'NSFW<br>analysis', 'color': '#27AE60', 'shape': 'rect'},
    
    # Second row of modules
    'welcome': {'x': 2, 'y': 4.5, 'text': 'Welcome<br>greet users', 'color': '#27AE60', 'shape': 'rect'},
    'federation': {'x': 4, 'y': 4.5, 'text': 'Federation<br>cross-group', 'color': '#E74C3C', 'shape': 'rect'},
    'filter': {'x': 6, 'y': 4.5, 'text': 'Filter<br>blacklist', 'color': '#27AE60', 'shape': 'rect'},
    'admin': {'x': 8, 'y': 4.5, 'text': 'Admin<br>logs, stats', 'color': '#27AE60', 'shape': 'rect'},
    
    'database': {'x': 10, 'y': 3, 'text': 'Database', 'color': '#F39C12', 'shape': 'cylinder'},
    'response': {'x': 6, 'y': 1.5, 'text': 'Response sent<br>to user', 'color': '#4A90E2', 'shape': 'circle'}
}

# Add nodes with different shapes and better sizing
for node_id, node in nodes.items():
    if node['shape'] == 'diamond':
        # Diamond shape for decision node
        fig.add_trace(go.Scatter(
            x=[node['x']], 
            y=[node['y']],
            mode='markers+text',
            text=node['text'],
            textposition='middle center',
            marker=dict(size=100, color=node['color'], opacity=0.9, symbol='diamond'),
            textfont=dict(color='white', size=11, family='Arial Black'),
            showlegend=False,
            hoverinfo='none'
        ))
    elif node['shape'] == 'circle':
        # Circular nodes for start/end
        fig.add_trace(go.Scatter(
            x=[node['x']], 
            y=[node['y']],
            mode='markers+text',
            text=node['text'],
            textposition='middle center',
            marker=dict(size=120, color=node['color'], opacity=0.9, symbol='circle'),
            textfont=dict(color='white', size=11, family='Arial Black'),
            showlegend=False,
            hoverinfo='none'
        ))
    else:
        # Rectangular nodes for processes
        fig.add_trace(go.Scatter(
            x=[node['x']], 
            y=[node['y']],
            mode='markers+text',
            text=node['text'],
            textposition='middle center',
            marker=dict(size=100, color=node['color'], opacity=0.9, symbol='square'),
            textfont=dict(color='white', size=10, family='Arial Black'),
            showlegend=False,
            hoverinfo='none'
        ))

# Define main flow connections
main_connections = [
    ('start', 'bot'),
    ('bot', 'gban_check'),
    ('gban_check', 'ban_stop', 'Yes'),
    ('gban_check', 'route', 'No')
]

# Module connections from route
module_connections = [
    ('route', 'moderation'),
    ('route', 'music'),
    ('route', 'antispam'),
    ('route', 'nsfw'),
    ('route', 'welcome'),
    ('route', 'federation'),
    ('route', 'filter'),
    ('route', 'admin')
]

# Database connections
db_connections = [
    ('moderation', 'database'),
    ('music', 'database'),
    ('antispam', 'database'),
    ('nsfw', 'database'),
    ('welcome', 'database'),
    ('federation', 'database'),
    ('filter', 'database'),
    ('admin', 'database')
]

# Response connections
response_connections = [
    ('moderation', 'response'),
    ('music', 'response'),
    ('antispam', 'response'),
    ('nsfw', 'response'),
    ('welcome', 'response'),
    ('federation', 'response'),
    ('filter', 'response'),
    ('admin', 'response')
]

# Add all connections with arrows
all_connections = main_connections + module_connections + db_connections + response_connections

for connection in all_connections:
    start_node = connection[0]
    end_node = connection[1]
    start = nodes[start_node]
    end = nodes[end_node]
    
    # Choose line color based on connection type
    if start_node == 'route' or end_node == 'route':
        line_color = '#4A90E2'  # Blue for main routing
    elif end_node == 'database':
        line_color = '#F39C12'  # Orange for database
    elif end_node == 'response':
        line_color = '#27AE60'  # Green for responses
    else:
        line_color = '#333333'  # Dark gray for others
    
    fig.add_trace(go.Scatter(
        x=[start['x'], end['x']], 
        y=[start['y'], end['y']],
        mode='lines',
        line=dict(color=line_color, width=2),
        showlegend=False,
        hoverinfo='none'
    ))
    
    # Add arrow at end of line
    fig.add_annotation(
        x=end['x'],
        y=end['y'],
        ax=start['x'],
        ay=start['y'],
        xref='x', yref='y', axref='x', ayref='y',
        arrowhead=2,
        arrowsize=1,
        arrowwidth=2,
        arrowcolor=line_color,
        showarrow=True,
        text=""
    )

# Add decision labels
fig.add_annotation(
    x=4.2, y=8.2,
    text="Yes",
    showarrow=False,
    font=dict(size=12, color='#E74C3C', family='Arial Black'),
    bgcolor='white',
    bordercolor='#E74C3C',
    borderwidth=1
)

fig.add_annotation(
    x=7.8, y=8.2,
    text="No",
    showarrow=False,
    font=dict(size=12, color='#4A90E2', family='Arial Black'),
    bgcolor='white',
    bordercolor='#4A90E2',
    borderwidth=1
)

# Update layout for better appearance
fig.update_layout(
    title="Algora Telegram Bot Architecture",
    xaxis=dict(
        showgrid=False, 
        zeroline=False, 
        showticklabels=False, 
        range=[0, 12]
    ),
    yaxis=dict(
        showgrid=False, 
        zeroline=False, 
        showticklabels=False, 
        range=[0, 13]
    ),
    plot_bgcolor='white',
    showlegend=False,
    font=dict(size=14)
)

# Save the chart
fig.write_image("algora_bot_architecture.png")
fig.write_image("algora_bot_architecture.svg", format="svg")

print("Improved flowchart saved as PNG and SVG")