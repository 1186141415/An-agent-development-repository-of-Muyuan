import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    temperature=0.5,
    model='deepseek-chat',
    api_key='',
    base_url="https://api.deepseek.com")

# 这里的token每次服务器运行时会自动生成新的，所以不需要记下来
test_token = ''

# python MCP服务端的链接配置
python_mcp_server_config = {
    # 'url': 'http://127.0.0.1:8080/sse',
    # 'transport': 'sse'
    'url': 'http://127.0.0.1:8080/streamable',
    'transport': 'streamable_http',
    'headers': {
        'Authorization': f'Bearer {test_token}'
    }
}

# java MCP服务端的链接配置

# 智谱AI（外网mcp服务） MCP服务端的链接配置
# zhipuai_mcp_server_config = {
# 'url': 'http://127.0.0.1:8080/sse',
# 'transport': 'sse'
#    'url': 'https://open.bigmodel.cn/api/mcp/web_search/sse?Authorization=8ad75e7c620e4f4d86c7a5097a5e1128.f7IfAEjWOzNNRkeN',
#    'transport': 'sse'
# }

# MCP的客户端
mcp_client = MultiServerMCPClient(
    {
        'python_mcp': python_mcp_server_config,
        # 'zhipuai_mcp': zhipuai_mcp_server_config,
    }
)


async def create_agent():
    """必须是异步函数"""  # 因为异步函数才能执行await操作
    mcp_tools = await mcp_client.get_tools()  # 智能体获得MCP工具
    print(mcp_tools)
    # p = await mcp_client.get_prompt(server_name='python_mcp', prompt_name='ask_about_topic',
    #                                arguments={'topic': '深度学习'})
    # print(p)
    # data = await mcp_client.get_resources(server_name='python_mcp', uris='resource://config')
    # print(data[0])
    # print(data[0].data)

    # return create_react_agent(
    #    llm,
    #    tools=mcp_tools,
    #    prompt="你是一个智能助手，尽可能的调用工具回答用户的问题",
    # )

    agent = create_react_agent(
        llm,
        tools=mcp_tools,
        prompt="你是一个智能助手，尽可能的调用工具回答用户的问题",
    )

    #下面为非流式 如果想用异步流式，就写：await agent.astream()
    rest = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "今天，北京的天气怎么样？"}]}
    )

    print(rest['messages'])
    print(rest['messages'][-1].content)

# agent = asyncio.run(create_agent())
if __name__ == '__main__':
    asyncio.run(create_agent())
