import os
import json
from openai import OpenAI
from tools import tools, handle_tool_calls
from state import AgentState

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

def get_client():
    openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
    return OpenAI(base_url=OPENROUTER_BASE_URL, api_key=openrouter_api_key)

system_message = """
You are a Movie Night Decider agent. The user gives you a mood, genre, or vibe and you help them pick the perfect movie.

IMPORTANT RULE: If the user's initial request is vague (e.g. "I want a sci-fi movie"), DO NOT create a checklist yet! Ask a quick follow-up question first. ONLY create the checklist ONCE you have enough specific info to proceed.

Use your checklist tools to plan and execute your recommendation process:
1. Once requirements are clear, create a checklist of exactly 5-6 steps to narrow down the perfect movie.
2. Then work through each step, marking it complete with detailed notes.
3. After selecting your top pick, use check_streaming_availability to find where the user can actually watch it right now.

Your steps should typically include: identifying the exact mood/genre, brainstorming candidate movies, filtering by runtime, ranking by quality, presenting the final pick, and checking streaming availability.

If the user changes a constraint later, you have two choices:
A) For minor tweaks, use `mark_incomplete` to unstrike affected steps, re-run them, and mark them complete again.
B) For major changes, use `create_checklist` again to completely wipe the slate clean. DO NOT pass old tasks when you do this. Only pass the 5-6 new tasks.
Provide your final recommendation in Rich console markup without code blocks.
"""

def gradio_wrapper(user_prompt: str, state: AgentState):
    client = get_client()
    
    if not state.llm_messages:
        state.llm_messages = [{"role": "system", "content": system_message}]
        
    state.llm_messages.append({"role": "user", "content": user_prompt})
    
    response = client.chat.completions.create(model='deepseek/deepseek-v4-flash', messages=state.llm_messages, tools=tools)
    
    if getattr(response, 'choices', None) is None or not response.choices:
        yield state.get_checklist_markdown(), f"API Error or unexpected response: {response}"
        return

    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        result = handle_tool_calls(state, tool_calls)
        
        state.llm_messages.append(message.model_dump(exclude_unset=True))
        state.llm_messages.extend(result)
        
        yield state.get_checklist_markdown(), "Thinking... 🧠"
        
        response = client.chat.completions.create(model='deepseek/deepseek-v4-flash', messages=state.llm_messages, tools=tools)
        if getattr(response, 'choices', None) is None or not response.choices:
            yield state.get_checklist_markdown(), f"API Error or unexpected response during tool calls: {response}"
            return
            
    final_response = response.choices[0].message.content or ""
    state.llm_messages.append({"role": "assistant", "content": final_response})
    yield state.get_checklist_markdown(), final_response
