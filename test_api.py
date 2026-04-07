"""Chức năng: Kiểm tra kết nối Claude hoặc OpenAI qua LangChain bằng cách nạp biến môi trường và gọi một lời chào đơn giản.
Creatby: Nguyễn Thùy Linh - 7/4/2026
Updateby: Nguyễn Thùy Linh - 7/4/2026
@returns None
"""

import os
from pathlib import Path

from langchain_anthropic import ChatAnthropic
from anthropic import NotFoundError as AnthropicNotFoundError
from langchain_openai import ChatOpenAI


def load_env_file() -> None:
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def main() -> int:
    load_env_file()

    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    claude_model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")

    if anthropic_api_key:
        llm = ChatAnthropic(model=claude_model)
    elif openai_api_key and openai_api_key.startswith("sk-ant-"):
        os.environ.setdefault("ANTHROPIC_API_KEY", openai_api_key)
        llm = ChatAnthropic(model=claude_model)
    elif openai_api_key:
        llm = ChatOpenAI(model="gpt-4o-mini")
    else:
        print("Thiếu ANTHROPIC_API_KEY hoặc OPENAI_API_KEY trong file .env")
        return 1

    try:
        print(llm.invoke("Xin chào?").content)
    except AnthropicNotFoundError:
        print(
            f"Model Claude '{claude_model}' không tồn tại hoặc tài khoản của bạn chưa có quyền dùng model này. "
            "Hãy đổi CLAUDE_MODEL trong .env sang một model hợp lệ."
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
