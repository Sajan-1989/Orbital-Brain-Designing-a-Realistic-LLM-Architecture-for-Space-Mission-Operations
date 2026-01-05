import os
from dotenv import load_dotenv
load_dotenv() 

from anthropic import AnthropicBedrock

client_claude = AnthropicBedrock(
    aws_access_key= os.getenv("AWS_ACCESS_KEY"),
    aws_secret_key=os.getenv("AWS_SECRET_KEY"),
    aws_region=os.getenv("AWS_REGION"),
)
