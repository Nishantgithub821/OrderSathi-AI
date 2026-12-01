
from config.model_config import llm

# Send a test message to the local model
response = llm.invoke(
    "You are OrderSathi AI. Say hello in one short sentence."
)

print(response.content)
