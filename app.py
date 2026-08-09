import gradio as gr
from dotenv import load_dotenv
import os

# Load environment variables (such as TMDB_API_KEY, OPENROUTER_API_KEY)
load_dotenv(override=True)

from agent import gradio_wrapper
from state import AgentState

# Create the application state
agent_state = AgentState()

def chat_step(user_text, history):
    # Gradio 5+ requires dictionary format for messages
    history.append({"role": "user", "content": user_text})
    history.append({"role": "assistant", "content": ""})
    
    for checklist_md, bot_text in gradio_wrapper(user_text, agent_state):
        history[-1]["content"] = bot_text
        yield history, checklist_md, ""

def clear_chat():
    agent_state.llm_messages.clear()
    agent_state.checklist.clear()
    agent_state.completed.clear()
    return [], "*Checklist log will appear here...*"

# Script to force dark mode
dark_mode_js = """
function() { 
    setTimeout(function() {
        document.body.classList.remove('light');
        document.body.classList.add('dark'); 
        var app = document.querySelector('gradio-app');
        if (app) {
            app.classList.remove('light');
            app.classList.add('dark');
        }
    }, 100);
}
"""

with gr.Blocks() as demo:
    gr.Markdown("# 🍿 Movie Night Decider AI")
    
    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(label="Movie Chat")
            user_input = gr.Textbox(label="What mood/genre are you looking for?", placeholder="e.g., A funny romantic comedy...")
            with gr.Row():
                submit_btn = gr.Button("Send", variant="primary")
                clear_btn = gr.Button("Clear History")
        with gr.Column(scale=1):
            log_box = gr.Markdown(value="*Checklist log will appear here...*")
            
    submit_btn.click(fn=chat_step, inputs=[user_input, chatbot], outputs=[chatbot, log_box, user_input])
    user_input.submit(fn=chat_step, inputs=[user_input, chatbot], outputs=[chatbot, log_box, user_input])
    clear_btn.click(fn=clear_chat, inputs=[], outputs=[chatbot, log_box])
    
    # Reliably execute dark mode JS on page load
    demo.load(fn=None, inputs=None, outputs=None, js=dark_mode_js)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))

    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        theme=gr.themes.Soft()
    )
