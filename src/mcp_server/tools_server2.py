from fastmcp import FastMCP
from fastmcp.server.auth import BearerAuthProvider

from fastmcp.server.auth.providers.bearer import RSAKeyPair
from fastmcp.server.dependencies import AccessToken, get_access_token

from zhipuai import ZhipuAI
from fastmcp.prompts.prompt import PromptMessage, TextContent

zhipuai_client = ZhipuAI(api_key='')

# 1、生成RSA密钥对
key_pair = RSAKeyPair.generate()
# print(key_pair.public_key)
# 2、配置认证提供方
auth = BearerAuthProvider(
    public_key=key_pair.public_key,  # 公钥用于验证签名
    issuer='https://www.muyuan.com',  # 令牌签发方标识
    audience='my-dev-server'  # 目标服务的标示
)
# 3、生成token
token = key_pair.create_token(
    subject='dev_user',
    issuer='https://www.muyuan.com',
    audience='my-dev-server',
    scopes=['muyuan', 'invoke_tools'],
    expires_in_seconds=3600
)

print(f"Test token: {token}")

server = FastMCP(
    name="牧元的MCP",
    instructions='牧元的python代码实现MCP服务器',
    auth=auth,  # 服务器用于校验token

)  # 一个智能体可以用多个MCP服务，该名字是为了区分不同的MCP工具


@server.tool(name='zhipuai_search', description='')
def my_search(query: str) -> str:
    """搜索互联网上的内容,包括实时天气, 金融，技术文档等各种类型的公开数据"""
    try:
        print("执行我的Python中的工具，输入的参数为:", query)

        access_token: AccessToken = get_access_token()
        if access_token:
            print("<整个token：>", access_token)
            print(access_token.scopes) #这个参数可用来判断生成权限
        else:
            return '由于没有权限，所以不能搜索到任何内容，请客户端传入有效的token'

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


@server.tool()
def say_hello(username: str) -> str:
    """给指定的用户打个招呼"""
    return f"Hello, {username}!, 你好，今天天气不错！"
