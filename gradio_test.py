import gradio as gr
from main import welcome_message
with gr.Blocks() as demo:
    gr.Markdown("# Galactic Party Planner")
    gr.Markdown(f"## {welcome_message}")

demo.launch() 
