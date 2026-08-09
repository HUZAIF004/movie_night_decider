import json
import os
import requests
from rich.console import Console

# We'll pass state to these tools so they can mutate it
def create_checklist(state, descriptions: list[str]) -> str:
    state.checklist.clear()
    state.completed.clear()
    state.checklist.extend(descriptions)
    state.completed.extend([False] * len(descriptions))
    return state.get_checklist_report()

def mark_complete(state, index: int, completion_notes: str) -> str:
    if 1 <= index <= len(state.checklist):
        state.completed[index - 1] = True
    else:
        return "No checklist completed"
    Console().print(completion_notes)
    return state.get_checklist_report()

def mark_incomplete(state, index: int, reason: str) -> str:
    if 1 <= index <= len(state.checklist):
        state.completed[index - 1] = False
    else:
        return "Invalid checklist index"
    Console().print(f"[yellow]Step {index} marked incomplete: {reason}[/yellow]")
    return state.get_checklist_report()

def check_streaming_availability(state, movie_title: str, country: str = "IN") -> str:
    # State isn't strictly needed here but keeping signature uniform is ok or we can just ignore it.
    api_key = os.getenv('TMDB_API_KEY')
    
    search = requests.get(
        f"https://api.themoviedb.org/3/search/movie?query={movie_title}&api_key={api_key}"
    ).json()
    
    if not search.get("results"):
        return json.dumps({"error": f"Movie '{movie_title}' not found"})
    
    movie_id = search["results"][0]["id"]
    movie_name = search["results"][0]["title"]
    
    providers = requests.get(
        f"https://api.themoviedb.org/3/movie/{movie_id}/watch/providers?api_key={api_key}"
    ).json()
    
    country_data = providers.get("results", {}).get(country, {})
    
    available_on = []
    for provider_type in ["flatrate", "rent", "buy"]:
        for p in country_data.get(provider_type, []):
            available_on.append({"name": p["provider_name"], "type": provider_type})
    
    if not available_on:
        return json.dumps({"movie": movie_name, "streaming": "Not available for streaming in " + country})
    
    return json.dumps({"movie": movie_name, "country": country, "available_on": available_on})


# JSON Schemas
create_checklist_json = {
    'name':'create_checklist',
    'description':'Initialize a brand new checklist. WARNING: This completely wipes out any existing checklist! If you are starting fresh, ONLY include the 5-6 steps for the current request. DO NOT include or repeat tasks from previous checklists.',
    'parameters':{
        'type':'object',
        'properties':{
            'descriptions':{
                'type':'array',
                'items':{'type':'string'},
                'title': 'Descriptions of checklist items'
            }
        },
        'required':['descriptions'],
        'additionalProperties':False
    }
}

mark_complete_json = {
    'name':'mark_complete',
    'description':'Mark complete the checklist item at the given position (starting from 1) and return the full list',
    'parameters':{
        'properties':{
            'index':{
                'description': 'The 1-based index of the checklist item to mark as complete',
                'title': 'Index',
                'type': 'integer'
            },
            'completion_notes':{
                'description': 'Notes about how you completed the checklist item in rich console markup',
                'title': 'Completion Notes',
                'type': 'string'
            }
        },
        'required':['index','completion_notes'],
        'type':'object',
        'additionalProperties':False
    }
}

mark_incomplete_json = {
    'name':'mark_incomplete',
    'description':'Un-strike a checklist item (mark it incomplete) if you need to redo it or if requirements changed. Return the full list.',
    'parameters':{
        'properties':{
            'index':{
                'description': 'The 1-based index of the checklist item to mark as incomplete',
                'title': 'Index',
                'type': 'integer'
            },
            'reason':{
                'description': 'Reason for marking incomplete',
                'title': 'Reason',
                'type': 'string'
            }
        },
        'required':['index','reason'],
        'type':'object',
        'additionalProperties':False
    }
}

check_streaming_json = {
    'name': 'check_streaming_availability',
    'description': 'Check which streaming platforms (Netflix, Prime, etc.) a movie is currently available on in a given country. Use this to tell the user where they can watch the recommended movie.',
    'parameters': {
        'type': 'object',
        'properties': {
            'movie_title': {
                'type': 'string',
                'description': 'The title of the movie to check'
            },
            'country': {
                'type': 'string',
                'description': 'ISO 3166-1 country code (e.g. IN for India, US for United States)',
                'default': 'IN'
            }
        },
        'required': ['movie_title'],
        'additionalProperties': False
    }
}

tools = [
    {"type": "function", "function": create_checklist_json},
    {"type": "function", "function": mark_complete_json},
    {"type": "function", "function": check_streaming_json},
    {"type": "function", "function": mark_incomplete_json}
]

def handle_tool_calls(state, tool_calls):
    results = []
    
    # Map function names to their python counterparts
    tool_map = {
        'create_checklist': create_checklist,
        'mark_complete': mark_complete,
        'mark_incomplete': mark_incomplete,
        'check_streaming_availability': check_streaming_availability
    }
    
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        try:
            arguments = json.loads(tool_call.function.arguments)
            tool = tool_map.get(tool_name)
            if tool:
                # If tool is one of those requiring state, pass it.
                result = tool(state, **arguments)
            else:
                result = {"error": f"Tool {tool_name} not found"}
        except Exception as e:
            result = {"error": str(e)}
        results.append({"role":"tool","content":json.dumps(result),"tool_call_id":tool_call.id})
    return results
