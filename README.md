### **Enterprise AI Copywriter** 

### 

##### This is an automated, enterprise-level AI copywriting tool built as a part of the DecodeLabs Internship project. It takes raw inputs (products, platform, tone) and dynamically orchestrates them into a master prompt to generate highly structured, platform-specific marketing copy using the Groq API.

### 

### **Key Features**

### 

##### **D**ynamic Prompt Orchestration: Automatically adjusts constraints based on the selected platform (e.g., Twitter character limits, LinkedIn professional formatting).

##### 

##### Asynchronous Batch Processing: Uses asyncio to process multiple products concurrently, drastically reducing generation time.

##### 

##### Strict Output Validation: Uses Pydantic to ensure the AI output strictly adheres to a predefined JSON schema.

##### 

##### Enterprise Retry Shield: Implements Tenacity with exponential backoff to handle network errors and API rate limits gracefully via Semaphore gating.

##### 

### **Technologies Used**

### 

##### Python 3.x

##### 

##### Groq API (Llama 3.1)

##### 

##### Pydantic

##### 

##### Tenacity

##### 

##### Asyncio

### 

### **How to Run**

### 

##### Clone this repository.

##### 

##### Install the required dependencies:

##### 

##### pip install -r requirements.txt

##### 

##### 

##### Open the run.py file and replace **"ENTER\_YOUR\_GROQ\_API\_KEY\_HERE"** with your **actual Groq API key**.

##### 

##### Run the script from the terminal:

##### 

##### **python run.py --products "Smartwatch" "Laptop" --platform "LinkedIn" --tone "Professional"**



