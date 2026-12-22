"""从命令行通过 Function Calling 分发器运行 DeepSeek 网页搜索。"""

import argparse
import json
import sys

if __package__:
    from .websearch import DEFAULT_COUNT, TOOL_NAME, SearchError, dispatch_tool_calls
else:
    from websearch import DEFAULT_COUNT, TOOL_NAME, SearchError, dispatch_tool_calls


def main() -> int:
    parser = argparse.ArgumentParser(description="通过 websearch 工具调用 DeepSeek Search")
    parser.add_argument("query", nargs="?", help="要搜索的问题，省略时启动后输入")
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT, help="结果条数（1～50）")
    parser.add_argument("--need-content", action="store_true", help="返回网页正文")
    args = parser.parse_args()

    query = args.query
    if query is None:
        try:
            query = input("请输入问题：")
        except (EOFError, KeyboardInterrupt):
            print("\n已结束输入。", file=sys.stderr)
            return 1

    arguments = {"query": query, "count": args.count, "need_content": args.need_content}
    tool_calls = [
        {
            "id": "call_websearch_1",
            "type": "function",
            "function": {
                "name": TOOL_NAME,
                "arguments": json.dumps(arguments, ensure_ascii=False),
            },
        }
    ]

    try:
        tool_message = dispatch_tool_calls(tool_calls)[0]
    except (SearchError, ValueError) as exc:
        print(f"搜索失败：{exc}", file=sys.stderr)
        return 1

    results = json.loads(tool_message["content"])["results"]
    if not results:
        print("未找到相关结果。")
        return 0

    print("\n搜索结果")
    for index, result in enumerate(results, start=1):
        print(f"\n{index}. {result['title']}")
        summary = result.get("summary") or result.get("snippet")
        if summary:
            print(summary)
        print(result["url"])
        if args.need_content and result.get("content"):
            print(result["content"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
