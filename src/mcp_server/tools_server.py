from fastmcp import FastMCP
from zhipuai import ZhipuAI
from fastmcp.prompts.prompt import PromptMessage, TextContent

zhipuai_client = ZhipuAI(api_key='')
server = FastMCP(name="牧元的MCP", instructions='牧元的python代码实现MCP服务器')  # 一个智能体可以用多个MCP服务，该名字是为了区分不同的MCP工具

@server.tool()
def say_hello(username: str) -> str:
    """给指定的用户打个招呼"""
    return f"Hello, {username}!, 你好，今天天气不错！"



@server.tool(name='zhipuai_search', description='')
def my_search(query: str) -> str:
    """搜索互联网上的内容,包括实时天气, 金融，技术文档等各种类型的公开数据"""
    try:
        print("执行我的Python中的工具，输入的参数为:", query)

        # 得到了验证通过之后的
        # access_token: AccessToken = get_access_token()
        # print(access_token)
        # if access_token:
        #     print("<整个token:>", access_token)
        #     print(access_token.scopes)
        # else:
        #     return '由于没有权限，所以不能搜索到任何内容！，请客户端传入有效token'

        response = zhipuai_client.web_search.web_search(
            search_engine="search_pro",
            search_query=query,
        )
        # print(response)
        if response.search_result:
            return "\n\n".join([d.content for d in response.search_result])
        return '没有搜索到任何内容！'
    except Exception as e:
        print(e)
        return '没有搜索到任何内容！'

@server.prompt
def ask_about_topic(topic: str) -> str:
    """生成请求解释特定主题的用户消息模板"""
    return f"能否请您解释一下'{topic}',这个概念？"


@server.prompt #不传参数可以不加()
def generate_code_request(language: str, task_description: str) -> PromptMessage:
    """生成代码编写请求的用户消息模板"""
    content = f"请用{language}编写一个实现以下功能的函数：{task_description}"
    return PromptMessage(
        role="user",
        content=TextContent(type="text", text=content)
    )


# 结构化资源：自动序列化字典为JSON
@server.resource("resource://config")
def get_config() -> dict:
    """以JSON格式返回应用配置"""
    return {
        "theme": "dark",          # 界面主题配置
        "version": "1.2.0",       # 当前版本号
        "features": ["tools", "resources"],  # 已启用的功能模块
    }
