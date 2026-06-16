import argparse
import json
import asyncio
from pydantic import BaseModel, Field
from groq import AsyncGroq
from tenacity import retry, wait_random_exponential, stop_after_attempt

# --- Pydantic Validation (Defining the output structure) ---
class MarketingCopy(BaseModel):
    platform: str = Field(..., description="The target platform, e.g., LinkedIn, Twitter")
    headline: str = Field(..., description="Catchy headline for the post")
    body_text: str = Field(..., description="The main marketing text")
    hashtags: list[str] = Field(..., description="List of relevant hashtags")

# --- CLI Setup (Handling user inputs) ---
def get_user_input():
    parser = argparse.ArgumentParser(description="Automated Copywriting & Tone Transformer")
    # Using nargs='+' allows the user to input multiple products at once
    parser.add_argument("--products", type=str, nargs='+', required=True, help="List of Product Names (separated by spaces)")
    parser.add_argument("--platform", type=str, required=True, help="Target Platform (e.g., Twitter)")
    parser.add_argument("--tone", type=str, required=True, help="Target Tone (e.g., Witty, Professional)")
    return parser.parse_args()

# --- Master Template (Building the system prompt) ---
def compile_prompt(product_name, platform, tone):
    platform_rules = ""
    if platform.lower() in ["twitter", "x"]:
        platform_rules = "- The body text MUST be strictly under 280 characters."
    elif platform.lower() == "linkedin":
        platform_rules = "- Use professional formatting. Include bullet points if appropriate."
    
    schema_structure = MarketingCopy.model_json_schema()

    system_template = f"""
    You are an expert, high-end copywriter. Your task is to write marketing copy based on the user's variables.
    
    Variables:
    - Product: {product_name}
    - Platform: {platform}
    - Tone: {tone}
    
    Strict Rules:
    {platform_rules}
    - You must output exactly according to the requested JSON schema structure.
    - Do not add any extra conversational text outside the JSON.
    
    Expected JSON Schema:
    {json.dumps(schema_structure, indent=2)}
    """
    return system_template

# --- Retry Shield (Handling network failures gracefully) ---
# This decorator will automatically retry the API call up to 3 times if it fails
@retry(wait=wait_random_exponential(min=1, max=10), stop=stop_after_attempt(3))
async def safe_api_call(client, compiled_prompt, model_temperature):
    response = await client.chat.completions.create(
        model="llama-3.1-8b-instant", 
        messages=[{"role": "user", "content": compiled_prompt}],
        temperature=model_temperature,
        max_tokens=500,
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content

# --- Asynchronous Engine (Processing a single task) ---
async def process_single_product(client, product_name, platform, tone, request_gate):
    # The semaphore ensures we don't exceed the allowed concurrent request limit
    async with request_gate:
        print(f"[{product_name}] Processing started...")
        compiled_prompt = compile_prompt(product_name, platform, tone)
        
        # Adjust temperature based on the requested tone
        model_temperature = 0.8 if tone.lower() in ["witty", "creative", "fun", "funny"] else 0.2

        try:
            # Await the API call so other tasks can run while waiting for the response
            final_copy = await safe_api_call(client, compiled_prompt, model_temperature)
            parsed_result = json.loads(final_copy)
            
            print(f"[{product_name}] Success!")
            return {"product": product_name, "status": "success", "result": parsed_result}
            
        except Exception as e:
            print(f"[{product_name}]  Failed after retries: {str(e)}")
            return {"product": product_name, "status": "failed", "error": str(e)}

# --- Orchestrator (Managing multiple concurrent tasks) ---
async def main_async_runner(products, platform, tone):
    # WARNING: Insert your actual Groq API Key here
    api_key = "Your_API_Key" 
    
    # Initialize the asynchronous Groq client
    client = AsyncGroq(api_key=api_key)
    
    # Set a limit of maximum 5 concurrent requests to avoid rate limits
    request_gate = asyncio.Semaphore(5)
    
    # Create a task for each product
    pending_tasks = []
    for product in products:
        task = asyncio.create_task(process_single_product(client, product, platform, tone, request_gate))
        pending_tasks.append(task)
        
    # Run all tasks concurrently and wait for them to finish
    print("\n--- Initiating Concurrent Batch Processing ---\n")
    results = await asyncio.gather(*pending_tasks)
    
    # Display the final results
    print("\n--- Final Generation Report ---")
    for res in results:
        if res["status"] == "success":
            print(f"\n>> Product: {res['product']}")
            print(json.dumps(res['result'], indent=4))
        else:
            print(f"\n>> Product: {res['product']} (FAILED)")

# --- Main Entry Point ---
if __name__ == "__main__":
    print("Starting Enterprise Generation Engine...\n")
    user_args = get_user_input()
    
    # Use asyncio.run to execute the main asynchronous function
    asyncio.run(main_async_runner(user_args.products, user_args.platform, user_args.tone))