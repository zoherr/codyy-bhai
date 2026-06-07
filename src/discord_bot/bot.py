import discord
from discord.ext import commands
from src.graph.workflow import deep_agent_graph
from src.graph.state import AgentState

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Deep Agent Bot online as {bot.user}")


@bot.command(name="agent")
async def run_agent(ctx, *, task: str):
    msg = await ctx.send(f"🤖 **Deep Agent started**\n> {task}\n\n⏳ Planning...")

    initial_state: AgentState = {
        "task": task,
        "plan": [],
        "context": "",
        "files_read": [],
        "code_changes": [],
        "review_feedback": "",
        "test_result": "",
        "test_passed": False,
        "retry_count": 0,
        "final_report": "",
        "error": None,
    }

    await msg.edit(content=f"🤖 **Deep Agent started**\n> {task}\n\n🗺️ Planning...")

    try:
        result = await _run_graph(initial_state)
        await msg.edit(
            content=f"🤖 **Deep Agent Report**\n> {task}\n\n{result['final_report']}"
        )
    except Exception as e:
        await msg.edit(
            content=f"🤖 **Deep Agent Error**\n> {task}\n\n❌ Error: {str(e)}"
        )


async def _run_graph(state: AgentState) -> AgentState:
    import asyncio

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, deep_agent_graph.invoke, state)
    return result


def run_bot(token: str):
    bot.run(token)
