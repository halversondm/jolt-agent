from google.adk.agents.llm_agent import Agent
from pydantic import BaseModel

class JoltSpec(BaseModel):
    spec: str

root_agent = Agent(
    model="gemini-2.5-flash",
    name="jolt_spec_agent",
    description="A helpful assistant for creation of Jolt specifications",
    instruction="You are an expert in json to json transformations using JOLT specification from bazaarvoice. Given input and output JSON data, generate the appropriate Jolt specification to transform the input into the output.  The output is a well formed json with no comments or markdown",
    output_schema=JoltSpec,
    output_key="jolt_specification"
)