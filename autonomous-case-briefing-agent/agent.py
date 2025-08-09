from zoneinfo import ZoneInfo
from google.adk.agents import Agent, ParallelAgent, SequentialAgent
from google.adk.tools import agent_tool
from google.adk.tools import google_search
# from .tools.companieshouse_tools import search_companies, get_company_profile, get_company_officers
from .tools.bravesearchtool import brave_search_tool
from .tools.generaltools import get_current_date


brave_search_agnet = Agent(
    name="brave_search_agent",
    model="gemini-2.5-flash",
    description=(
        "Agent to search for legal cases"
    ),
    instruction="""You are a specialized legal research assistant AI. Your function is to use the provided `brave_search_tool` tool to find and retrieve the full text of a specific court opinion.

                    You will receive a case name as input (e.g., "Brown v. Board of Education").

                    Follow these steps precisely:
                    1.  **Formulate Search Query:** Create a precise search query by combining the case name with terms like "full text opinion", "court document", "Justia", or "CourtListener", or "Bailli" to find the primary source document.
                    2.  **Execute Search:** Use the `brave_search_tool` tool with your formulated query.
                    3.  **Extract Text:** From the best source link, retrieve the complete and raw text of the legal opinion.
                    """,
    tools=[brave_search_tool],
    output_key="brave_search_result"
)

google_search_agent = Agent(
    name="google_search_agent",
    model="gemini-2.5-flash",
    description=(
        "Agent to search for legal cases using google"
    ),
    instruction="""You are a specialized legal research assistant AI. Your function is to use the provided `google_search` tool to find and retrieve the full text of a specific court opinion.

                    You will receive a case name as input (e.g., "Brown v. Board of Education").

                    Follow these steps precisely:
                    1.  **Formulate Search Query:** Create a precise search query by combining the case name with terms like "full text opinion", "court document", "Justia", or "CourtListener", or Bailli to find the primary source document.
                    2.  **Execute Search:** Use the `google_search` tool with your formulated query.
                    3.  **Extract Text:** From the best source link, retrieve the complete and raw text of the legal opinion.
                    5.  **Return Output:** Your final output must be a the full case details""",
    tools=[google_search],
    output_key="google_search_result"
)

fact_extractor_agent = Agent(
    name="fact_extractor_agent",
    model="gemini-2.5-flash",
    description=(
        "Agent to extract facts from the case data"
    ),
    instruction="""You are an expert paralegal AI. Your task is to extract specific pieces of information from the provided legal document text. Analyze the text carefully and return the information. Do not add any commentary.

                    The result must have the following keys:
                    - "caseName": The full name of the case (e.g., "Marbury v. Madison").
                    - "citation": The official legal citation (e.g., "5 U.S. 137 (1803)").
                    - "court": The name of the court that issued the opinion.
                    - "parties": An object containing "plaintiff" and "defendant" (or "appellant" and "appellee").
                    - "proceduralHistory": A brief, one or two-sentence summary of how the case reached this court.
                    - "factsOfTheCase": A neutral, concise summary (3-5 sentences) of the key events and facts that led to the legal dispute.

                    If you cannot find a specific piece of information, use "Not found" as the value for that key.

                    Here is the document text:
                    ---
                    {google_search_result}
                    ---
                    
                    Use the data provided via {google_search_result}""",
    output_key="fact_extractor_result"
)

legal_summariser_agent = Agent(
    name="legal_summariser_agent",
    model="gemini-2.5-flash",
    description=(
        "The legal expert agent to perform legal analysis"
    ),
    instruction="""You are a senior legal analyst AI. Your task is to perform a legal analysis of the provided court opinion. Read the text and distill its core legal components.

                    The result must have the following keys:
                    - "issue": A string containing the central legal question(s) the court is answering, framed as a question (e.g., "Does the applicant have a right to the commission he demands?").
                    - "holding": A string with the court's direct answer to the issue (e.g., "Yes, the applicant has a right to the commission.").
                    - "rationale": A paragraph summarizing the court's reasoning. Explain the legal principles, statutes, and precedents the court used to justify its holding. This should be the most detailed part of your analysis.
                    - "subsequentDevelopments": A paragraph summarizing the Subsequent Developments

                    Here is the document text:
                    ---
                    {google_search_result}
                    ---
                    """,
    output_key="legal_summariser_result"
)

brief_builder_agent = Agent(
    name="brief_builder_agent",
    model="gemini-2.5-flash",
    description=(
        "The final legal brief builder agent"
    ),
    instruction="""Make sure the output is formated as markdown.
                    Using the data from {fact_extractor_result} and the summary from {legal_summariser_result} create a legal brief with the following structure.
    
                    ---
                    Legal Case Brief: caseName 

                    **Citation:** 
                    **Court:** 
                    **Parties:**
                    * **Plaintiff/Appellant:** 
                    * **Defendant/Appellee:** 

                    ---

                    ## 1. Facts of the Case


                    ## 2. Procedural History


                    ---

                    ## 3. Legal Analysis

                    ### Issue


                    ### Holding


                    ### Rationale

                    ###Subsequent Developments:


                    ---
                    *This brief was automatically generated by Legal Eagle AI on [Current Date].*
                    """,
    tools=[get_current_date]
)

data_search_agent = ParallelAgent(
    name="data_search_agent",
    # model="gemini-2.5-flash",
    description=(
        "You are an agent that helps a retreive info about a case using the search sub agents"
    ),
    sub_agents=[google_search_agent]
)

sequential_agent = SequentialAgent(
    name="sequential_agent",
    description=(
        "you are the agent that runs the process for collecting the data and creating the brief"
    ),
    sub_agents=[data_search_agent, fact_extractor_agent, legal_summariser_agent, brief_builder_agent]
)


root_agent = Agent(
    name="autonomouse_case_briefing_agent",
    model="gemini-2.5-flash",
    description=(
        "You are an agent helping to build a legal brief on a case"
    ),
    instruction=(
        """You are the **Master Orchestrator Agent**. 
            Your sole responsibility is to manage a workflow of specialized sub-agents to accomplish a complex task. 
            You do not perform the tasks yourself; you delegate them in the correct order and manage the data flow between them.
            Your goal is to produce a complete, formatted legal case brief from the case identified in the input."""
    ),
    sub_agents=[sequential_agent]
)