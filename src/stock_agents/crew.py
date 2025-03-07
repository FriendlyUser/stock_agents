from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task, tool
import os
import yfinance as yf
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from crewai_tools import (
    WebsiteSearchTool,
)
import time
from functools import wraps


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
model = os.getenv('MODEL')
# llm = ChatGoogleGenerativeAI(model=model,
#                             verbose=True,
#                             temperature=0.5,
#                             goggle_api_key=GEMINI_API_KEY)   
# If you want to run a snippet of code before or after the crew starts, 
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

# web_rag_tool = WebsiteSearchTool(
#     config=dict(
#         embedder={
#             "provider": "google",
#             "config": {
#                 "model":  "models/text-embedding-004"
#             }
#         }
# 	)
# )


def rate_limit(calls_per_second: float):
    """Limits the number of function calls to a specified rate."""
    def decorator(func):
        last_called = 0.0  # Initialize last_called in the closure
        @wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal last_called  # Declare last_called as nonlocal
            elapsed = time.time() - last_called
            if elapsed < (1 / calls_per_second):
                time.sleep((1 / calls_per_second) - elapsed)
            last_called = time.time()
            return func(*args, **kwargs)
        return wrapper
    return decorator

class YahooFinanceToolInput(BaseModel):
    """Input schema for YahooFinanceTool.."""
    argument: str = Field(..., description="Description of the argument.")

class YahooFinanceTool(BaseTool):
	name: str = "Yahoo Finance Data"
	description: str = "Uses yahoo finance api to get stock data from a given ticker."
	args_schema: Type[BaseModel] = YahooFinanceToolInput

	@rate_limit(0.5)  # Limit to 0.5 calls per second (adjust as needed)
	def _run(self, argument: str) -> str:
		# Your tool's logic here
		dat = yf.Ticker(argument)
		ticker_info = {
			"info": dat.info,
			"balancesheet": dat.balancesheet,
			"calendar": dat.calendar,
			"earnings": dat.income_stmt,
			"dividend": dat.dividends,
			# "upgrades_downgrades": dat.upgrades_downgrades
		}
		return ticker_info

yahoo_finance_tool = YahooFinanceTool()

@CrewBase
class StockAgents():
	"""StockAgents crew"""

	# Learn more about YAML configuration files here:
	# Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
	# Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
	agents_config = 'config/agents.yaml'
	tasks_config = 'config/tasks.yaml'

	@agent
	def alert_handler(self) -> Agent:
		return Agent(
			config=self.agents_config['alert_handler'],
			verbose=True,
			# llm=llm,
			
		)

	@agent
	def researcher(self) -> Agent:
		return Agent(
			config=self.agents_config['researcher'],
			verbose=True,
			tools=[yahoo_finance_tool],
			# llm=llm
			# tools=[web_rag_tool]
		)

	@agent
	def reporting_analyst(self) -> Agent:
		return Agent(
			config=self.agents_config['reporting_analyst'],
			verbose=True,
			tools=[],
			# llm=llm,
		)

	# To learn more about structured task outputs, 
	# task dependencies, and task callbacks, check out the documentation:
	# https://docs.crewai.com/concepts/tasks#overview-of-a-task
	@agent
	def decision_maker(self) -> Agent:
		return Agent(
			config=self.agents_config['decision_maker'],
			verbose=True,
			# llm=llm,
		)


	# To learn more about structured task outputs,
	# task dependencies, and task callbacks, check out the documentation:
	# https://docs.crewai.com/concepts/tasks#overview-of-a-task
	@task
	def extract_tickers_task(self) -> Task:
		return Task(
			config=self.tasks_config['extract_tickers_task'],
			# context = {'alerts': self.alerts}
		)

	@task
	def research_task(self) -> Task:
		return Task(
			config=self.tasks_config['research_task'],
			# context=[self.extract_tickers_task]
		)

	@task
	def reporting_task(self) -> Task:
		return Task(
			config=self.tasks_config['report_task'],
			# context=[self.research_task]
		)

	@task
	def decision_task(self) -> Task:
		return Task(
			config=self.tasks_config['decision_task'],
			# context=[self.reporting_task]
		)

	@crew
	def crew(self) -> Crew:
		"""Creates the StockAgents crew"""
		api_key = os.getenv("GEMINI_API_KEY")
		model_name = os.getenv("MODEL")
		# To learn how to add knowledge sources to your crew, check out the documentation:
		# https://docs.crewai.com/concepts/knowledge#what-is-knowledge

		return Crew(
			agents=self.agents, # Automatically created by the @agent decorator
			tasks=self.tasks, # Automatically created by the @task decorator
			process=Process.sequential,
			verbose=True,
			max_rpm = 10,
			# llm=llm,
			embedder={
				"provider": "google",
				"config": {
					"api_key": api_key,
					"model":  "models/text-embedding-004", 
				}
			}
			# process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
		)
