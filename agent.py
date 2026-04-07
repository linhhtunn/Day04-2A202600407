from typing import Annotated
from typing_extensions import TypedDict
from pathlib import Path
import json
import logging
import os

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from anthropic import NotFoundError as AnthropicNotFoundError

from tools import search_flights, search_hotels, calculate_budget


LOG_FILE = Path(__file__).with_name("test_results.md")
logger = logging.getLogger("travelbuddy_agent")
logger.setLevel(logging.INFO)

if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:
    LOG_FILE.write_text(
        "# Test Results - TravelBuddy Agent\n\n## Runtime Chat Log\n\n",
        encoding="utf-8",
    )
elif "## Runtime Chat Log" not in LOG_FILE.read_text(encoding="utf-8"):
    with LOG_FILE.open("a", encoding="utf-8") as log_file:
        log_file.write("\n## Runtime Chat Log\n\n")

if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("- %(asctime)s | %(message)s"))
    logger.addHandler(file_handler)
    logger.propagate = False


def load_env_file() -> None:
    """Nạp biến môi trường từ file .env cùng thư mục dự án.
    Hàm này chỉ gán giá trị khi biến chưa tồn tại trong môi trường hiện tại.
    """
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()


def get_trailing_tool_names(messages: list) -> list[str]:
    """Lấy danh sách tên tool ở cụm ToolMessage gần nhất cuối danh sách.
    Dùng để nhận biết lượt hiện tại đang tổng hợp kết quả sau khi tool chạy.
    """
    names = []
    for message in reversed(messages):
        if not isinstance(message, ToolMessage):
            break
        names.append(getattr(message, "name", "unknown_tool"))
    names.reverse()
    return names

# 1. Đọc System Prompt
with open(Path(__file__).with_name("system_prompt.txt"), "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()


# 2. Khai báo State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


# 3. Khởi tạo LLM và Tools
tools_list = [search_flights, search_hotels, calculate_budget]

anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
openai_api_key = os.getenv("OPENAI_API_KEY")
claude_model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if anthropic_api_key:
    llm = ChatAnthropic(model=claude_model)
elif openai_api_key and openai_api_key.startswith("sk-ant-"):
    os.environ.setdefault("ANTHROPIC_API_KEY", openai_api_key)
    llm = ChatAnthropic(model=claude_model)
elif openai_api_key:
    llm = ChatOpenAI(model=openai_model)
else:
    raise RuntimeError("Thiếu ANTHROPIC_API_KEY hoặc OPENAI_API_KEY trong file .env")

llm_with_tools = llm.bind_tools(tools_list)


# 4. Agent Node
def agent_node(state: AgentState):
    """Node xử lý chính của agent trong LangGraph.
    Chức năng:
    - Chèn System Prompt nếu thiếu.
    - Gọi LLM đã bind tool để quyết định hành động tiếp theo.
    - Ghi log quyết định: gọi tool, tổng hợp sau tool, hoặc trả lời trực tiếp.
    """
    messages = state["messages"]
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    trailing_tool_names = get_trailing_tool_names(messages)
    response = llm_with_tools.invoke(messages)

    # === LOGGING ===
    if response.tool_calls:
        logger.info("Agent decision: gọi tool")
        for tc in response.tool_calls:
            logger.info("Tool call: %s | args=%s", tc["name"], json.dumps(tc["args"], ensure_ascii=False))
            print(f"Gọi tool: {tc['name']} ({tc['args']})")
    elif trailing_tool_names:
        logger.info(
            "Agent decision: tổng hợp kết quả từ tool | tool_count=%s | tools=%s",
            len(trailing_tool_names),
            json.dumps(trailing_tool_names, ensure_ascii=False),
        )
        print("Tổng hợp kết quả từ tool")
    else:
        logger.info("Agent decision: không gọi tool")
        print("Trả lời trực tiếp")

    return {"messages": [response]}


# 5. Xây dựng Graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
tool_node = ToolNode(tools_list)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

graph = builder.compile()


# 6. Chat loop
if __name__ == "__main__":
    print("=" * 60)
    print("TravelBuddy - Trợ lý Du lịch Thông minh")
    print("Gõ 'quit' để thoát")
    print("=" * 60)

    while True:
        user_input = input("\nBạn: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break

        print("\nTravelBuddy đang suy nghĩ...")
        logger.info("User input: %s", user_input)
        try:
            result = graph.invoke({"messages": [("human", user_input)]})
            final = result["messages"][-1]
            turn_messages = result["messages"]
            last_human_index = -1
            for idx, message in enumerate(turn_messages):
                if isinstance(message, HumanMessage):
                    last_human_index = idx

            tool_calls_in_turn = []
            for message in turn_messages[last_human_index + 1 :]:
                if getattr(message, "tool_calls", None):
                    tool_calls_in_turn.extend(message.tool_calls)

            tool_names_in_turn = [tc.get("name", "unknown_tool") for tc in tool_calls_in_turn]
            logger.info(
                "Turn summary: tool_used=%s | tool_count=%s | tools=%s | tool_calls=%s",
                bool(tool_calls_in_turn),
                len(tool_calls_in_turn),
                json.dumps(tool_names_in_turn, ensure_ascii=False),
                json.dumps(tool_calls_in_turn, ensure_ascii=False),
            )
            logger.info("Final output: %s", final.content)
            print(f"\nTravelBuddy: {final.content}")
        except AnthropicNotFoundError:
            logger.info(
                "Final output: Model Claude '%s' không tồn tại hoặc tài khoản của bạn chưa có quyền dùng model này.",
                claude_model,
            )
            print(
                f"Model Claude '{claude_model}' không tồn tại hoặc tài khoản của bạn chưa có quyền dùng model này. "
                "Hãy đổi CLAUDE_MODEL trong .env sang một model hợp lệ."
            )
        except Exception as exc:
            logger.exception("Final output: lỗi khi chạy agent - %s", exc)
            print(f"\nTravelBuddy gặp lỗi: {exc}")
