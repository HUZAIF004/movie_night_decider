from utils import show

class AgentState:
    def __init__(self):
        self.checklist = []
        self.completed = []
        self.llm_messages = []
        
    def get_checklist_report(self) -> str:
        result = ''
        for index, item in enumerate(self.checklist):
            if self.completed[index]:
                result += f"Checklist #{index+1} : [green][strike]{item}[/strike][/green]\n"
            else:
                result += f"Checklist #{index+1} : {item}\n"
        show(result)
        return result

    def get_checklist_markdown(self) -> str:
        result = ""
        for index, item in enumerate(self.checklist):
            if self.completed[index]:
                result += f"- [x] ~~{item}~~\n"
            else:
                result += f"- [ ] {item}\n"
        return result
