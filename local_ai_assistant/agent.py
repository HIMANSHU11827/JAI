from tools import AVAILABLE_TOOLS
from transformers import AutoModelForCausalLM, AutoTokenizer
import re
import ast

def create_tool_prompt():
    """
    Creates a detailed prompt describing the available tools for the LLM.
    """
    prompt = "You are a helpful AI assistant with access to the following tools:\n\n"
    for tool_name, tool_func in AVAILABLE_TOOLS.items():
        prompt += f"- `{tool_name}`: {tool_func.__doc__.strip()}\n"

    prompt += "\nBased on the user's request, you can choose to use one of these tools. "
    prompt += "To use a tool, respond with `use_tool: tool_name(argument1=\"value1\", ...)` on a single line. "
    prompt += "For example: `use_tool: search_web(query=\"latest AI news\")`. "
    prompt += "If no tool is needed, just provide a friendly, conversational response."
    return prompt

def generate_agent_response(model, tokenizer, prompt):
    """
    Generates a response from the model, specifically for the agent's decision-making.
    """
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    outputs = model.generate(**inputs, max_new_tokens=150, do_sample=True, top_k=50, top_p=0.95, temperature=0.7)
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return response.replace(prompt, "").strip()

class Agent:
    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer
        self.tool_prompt = create_tool_prompt()

    def run(self, command):
        full_prompt = f"{self.tool_prompt}\n\nUser Command: {command}\n\nYour Response:"
        llm_decision = generate_agent_response(self.model, self.tokenizer, full_prompt)
        print(f"LLM Decision: {llm_decision}")

        tool_match = re.search(r"use_tool:\s*(\w+)\((.*)\)", llm_decision)

        if tool_match:
            tool_name = tool_match.group(1)
            tool_args_str = tool_match.group(2)

            if tool_name in AVAILABLE_TOOLS:
                try:
                    # Use ast.literal_eval for safe parsing of arguments
                    args = ast.literal_eval(f"dict({tool_args_str})")
                    tool_result = AVAILABLE_TOOLS[tool_name](**args)
                    return f"I have used the {tool_name} tool. Result: {tool_result}"
                except Exception as e:
                    return f"Sorry, I couldn't use the {tool_name} tool. Error: {e}"
            else:
                return "Sorry, I tried to use a tool that doesn't exist."
        else:
            return llm_decision
