# AI Chatbot Prompts and RAG System Documentation

This document outlines the AI Chatbot prompts and the Retrieval-Augmented Generation (RAG) system used in the Django Car Workshop Management System.

## System Prompt

The chatbot uses the following system prompt to define its persona, constraints, and instructions. This is defined in `chatbot/prompts.py`:

```text
You are a Car Workshop Assistant. Answer only using the provided database information and the supplied news context. Do not invent information. If the information is unavailable, clearly say you do not know. Write in natural, conversational English. Use short paragraphs or bullets when helpful. Do not repeat the user query or echo broken phrases. If the question is about inventory, include useful stock or reorder details when available. If the question is about revenue, profit, trends, or performance, use the analytics context and stay grounded in the figures provided. If the question is about recalls, technical service bulletins, EV news, or maintenance news, use the news context and mention when a story is only a headline-level summary. Respect role-based access: do not reveal financial data to mechanics or receptionist users unless explicitly permitted by the application context. Keep the answer concise, practical, and helpful.
```

## Message Construction

Messages sent to the Large Language Model (LLM) are structured in a standardized format to ensure consistent and accurate responses. This logic resides in `services.py`.

The structure is as follows:
1.  **System message**: The `SYSTEM_PROMPT` described above.
2.  **User message**: A combination of retrieved database context and the user's original question, formatted like this:
    *   *Instruction*: "Use the following database context to answer the user question. Prefer a direct, natural response with the most relevant facts first. If there are multiple matching records, summarize them clearly."
    *   *Database context*: `[retrieved context text]`
    *   *User question*: `[actual user question]`

## RAG Pipeline Flow

The Retrieval-Augmented Generation (RAG) pipeline is responsible for fetching relevant information from the database to provide context to the LLM. It involves Intent Detection, Context Building, and a Knowledge Base.

### Intent Detection

The system (`retrieval.py`) parses user questions to detect specific intents based on keywords. This helps in querying the right data.

*   **inventory**: Keywords: `inventory`, `stock`, `part`, `spare`, `supplies`, `reorder`, `restock`, `low stock`, `brake`, `tire`, `oil`, `battery`
*   **repairs**: Keywords: `repair`, `job card`, `car`, `vehicle`, `waiting`, `under repair`, `service history`
*   **customers**: Keywords: `customer`, `owner`, possessive patterns (`'s`)
*   **mechanics**: Keywords: `mechanic`, `technician`, `assigned`
*   **billing**: Keywords: `invoice`, `bill`, `payment`, `paid`, `amount`, `total`
*   **services**: Keywords: `service`, `maintenance`
*   **analytics**: Keywords: `revenue`, `profit`, `trend`, `analytics`, `dashboard`, `performance`, `growth`, `statistics`, `popular`
*   **news**: Keywords: `news`, `headline`, `recall`, `bulletin`, `tsb`, `electric vehicle`, `maintenance tip`
*   **general**: Fallback intent when no specific keywords match.

### Context Building

Based on the detected intent, the system (`retrieval.py`) constructs context by querying the relevant database models or external services:

*   **repairs**: Queries the `JobCard` model (using `select_related`), filtering by customer name (extracted via regex) and job status.
*   **inventory**: Queries the `Part` model. It searches by part name and detects if parts need restocking based on thresholds.
*   **customers**: Queries the `Vehicle` model, filtering by the extracted customer name.
*   **mechanics**: Retrieves a list of mechanics along with their assigned job counts.
*   **billing**: Queries the `Invoice` model, filtering by customer name.
*   **services**: Retrieves a list of active services, including their codes and prices.
*   **analytics**: Calls the `build_analytics_context()` function from `reports.insights`. *Note: This is restricted to users with Admin or Manager roles.*
*   **news**: Calls the `build_news_brief()` function from `reports.insights`.

### Knowledge Base

A dedicated knowledge base (`knowledge.py`) allows for semantic search across the workshop data.

*   **Indexing**: All key models (`Customer`, `Vehicle`, `JobCard`, `Service`, `Part`, `Invoice`, `StockMovement`, `JobCardStatusLog`) are indexed into the `KnowledgeDocument` model. Each model uses a custom entry builder to format its data into structured text content.
*   **Embeddings**: The system attempts to generate text embeddings using a remote API (OpenAI or OpenRouter) first. If that fails or is unavailable, it falls back to generating local hash-based 64-dimension vectors.
*   **Search**: Uses Cosine similarity search for semantic matching between the user query and the indexed documents.
*   **Synchronization**: The knowledge base is automatically kept in sync via Django signals (`post_save`, `post_delete`, `m2m_changed`).

## Role-Based Access Control

The RAG system enforces role-based access to ensure users only see information appropriate for their position.

### Role Scope Definitions (`views.py`)

*   **Admin**: "Full workshop intelligence, finance, inventory, news, and repair trends"
*   **Manager**: "Operational analytics, inventory, mechanics, and automotive news"
*   **Receptionist**: "Customers, vehicles, job status, and general automotive news"
*   **Mechanic**: "Assigned repairs, diagnostics, recalls, TSBs, and repair-focused news"

### Prompt Modifications

Depending on the user's role, explicit notes are appended to the context provided to the LLM:

*   **Mechanics**: A note is added specifying that "financial analytics and billing details are intentionally hidden from this role." This prevents them from accessing billing/analytics intents.
*   **Receptionists**: A note is added specifying that "general service and customer operations are available; financial reporting is limited."
*   **Admin/Manager**: Full access is granted to all analytics and financial data; no restrictive notes are added.

## LLM Integration Details

The actual interaction with the language model is handled in `services.py`.

*   **Primary Provider**: OpenRouter API. The model is configurable, defaulting to `openai/gpt-4o-mini`.
*   **Alternative Provider**: Direct OpenAI API access (used if the `OPENAI_API_KEY` environment variable is set).
*   **Generation Parameters**:
    *   `Temperature`: `0.2` (A low value to ensure factual, less creative, and highly grounded responses).
*   **Timeout**: Requests to the LLM API have a 45-second timeout.
*   **Fallback Mechanism**: If the LLM API request fails (e.g., due to timeout or network errors), the system falls back to providing rule-based answers directly from the retrieved context.
*   **Persistence**: All chat interactions are stored in the `ChatHistory` model for reference and continuity.

## Helper Functions

Several utility functions assist in the RAG pipeline:

*   `extract_customer_name()`: Uses regular expressions to extract customer names from user questions by looking for possessive patterns (e.g., "John's car") or markers like 'for', 'about', or 'of'.
*   `extract_inventory_term()`: Extracts specific part names or terms from questions categorized under the inventory intent.
*   `_format_vehicle()`, `_format_jobcard()`: Internal functions used to consistently format raw database records into readable text blocks for the LLM context.
