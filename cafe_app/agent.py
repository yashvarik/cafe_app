from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import ToolContext



MENU={
    "panner roll":{"price":100, "veg":True},
    "Chicken roll" :{"price":150,"veg":False},
    "Vada pav":{"price":50,"veg":True},
    "Franky":{"price":120,"veg":False},

}

DEFAULT_SPECIAL = "Masala dosa with free cold coffee"

MENU_TEXT="\n".join(
    f"-{item.title()}, {info['price']}, {'veg' if info['veg'] else 'non-veg'}" for item , info in MENU.items()
)


def save_Preference(name:str,diet:str,tool_context:ToolContext)->dict:
    """" Save the customer name and diet (veg or non-veg)
    Call this tool when you need to get the customrt name and diet preference."""

    tool_context.state['user.name']=name
    tool_context.state['user.diet']=diet.lower()

    return {'status':'success','message':f'Preference saved for {name} as {diet}'}


def add_to_order(item:str,tool_context:ToolContext)->dict:
    """Use this tool to add an item to the order. The item should be one of the items in the menu."""

    item=item.lower()

    if item not in MENU:
        return{"status":"error","message":f"{item} is not in the menu. Please choose from the menu."}
    order=tool_context.state.get('order',[])
    order=order + [item]
    tool_context.state['order']=order
    total=sum(MENU[i]['price'] for i in order)
    return {'status':'success','order':order,'total':total}


def get_today_special(tool_context:ToolContext)->dict:
    """Use this tool to get the today's special"""
    special=tool_context.state.get("app:todays_special")

    if special is None:
        special=DEFAULT_SPECIAL
        tool_context.state["app:todays_special"]=special
        return {'special':special}



root_agent = Agent(
    model=LiteLlm(model='ollama_chat/qwen3:8b'),
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction="""You are a yash cafe assistant that take order of customer
    
        MENU--text--
        customer name : {user.name?}
        customer diet :{user.diet?}
        current order :{order?}
        todays special :{app:todays_special?}

        -Greet the customer with their name if you know it
        -If the user mentions their name and diet call the save_preference tool to save it
        -When they want a item call add_to_order tool to add it to the order
        -If the todays special is not set call the get_today_special tool to get it and set it in the state
        _Don't suggest the non-veg items to the veg customers.
        -Keep the reply's short 

    
    
    
    """,

    tools=[ save_Preference, add_to_order, get_today_special ],
)
