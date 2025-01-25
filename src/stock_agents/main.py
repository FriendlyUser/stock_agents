#!/usr/bin/env python
import sys
import warnings
import os
import tempfile
import requests

from langtrace_python_sdk import langtrace
from dotenv import load_dotenv
load_dotenv()
LANGTRACE_API_KEY = os.getenv("LANGTRACE_API_KEY")
langtrace.init(api_key=LANGTRACE_API_KEY)


from stock_agents.crew import StockAgents

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def send_file_to_discord(file_path, webhook_url, message=None):
    """
    Send a file to a Discord channel using a webhook.
    """
    with open(file_path, 'rb') as file_to_send:
        files = {
            'file': file_to_send
        }
        payload = {
            'content': message or "Here is the output file"
        }
        response = requests.post(webhook_url, data=payload, files=files)
    return response

def run():
    """
    Run the crew.
    """
    sample_alert = """
    Subject: New 52 Week Lows
Body:
RBC Direct Investing Inc.

MARKET ALERT
as of Wednesday, 22 January 2025 10:03am ET

New 52-Week lows for TSX.

52 WEEK LOW

------------------------------------------------------------------------------
TLRY - Tilray Brands Inc
Last: 1.66 CAD                       Change%: -1.78%
Day Low: 1.64 CAD                    Prev. 52 Week Low: 1.65 CAD (01/14/2025) 
Prev. Close: 1.69 CAD

BLX - Boralex Inc
Last: 25.80 CAD                      Change%: -1.45%
Day Low: 25.74 CAD                   Prev. 52 Week Low: 25.83 CAD (01/10/2025) 
Prev. Close: 26.18 CAD

QSR - Restaurant Brands International Inc
Last: 86.94 CAD                      Change%: -0.08%
Day Low: 86.06 CAD                   Prev. 52 Week Low: 86.33 CAD (01/15/2025) 
Prev. Close: 87.01 CAD



MARKET PERFORMANCE
             Today     5 Day     1 Month     6 Month     One Year
-----------------------------------------------------------------
TSX Comp    +0.05%    +2.87%      +2.82%     +10.87%      +20.98%
DJIA        +0.28%    +3.83%      +3.05%      +9.39%      +16.60%
S&P 500     +0.62%    +4.18%      +2.63%      +9.56%      +25.77%
NASDAQ      +1.33%    +2.70%      +9.79%     +57.97%      +94.87%

-----------------------------------------------------------------
M=Millions, B=Billions
"""
    alerts = os.getenv('ALERTS', sample_alert)

    inputs = {
        'alerts': alerts
    }
    result = StockAgents().crew().kickoff(inputs=inputs)

    try:

        output_content = str(result.raw) if result is not None else "No output returned by StockAgents."
        output_file = "output.txt"
        with open(output_file, 'w') as fp:
            fp.write(result.raw)
        print("Are you getting here")
        # Send the file to Discord via webhook
        webhook_url = os.getenv('DISCORD_WEBHOOK')
        print("webhook_url", webhook_url)
        if webhook_url:
            response = send_file_to_discord(output_file, webhook_url, message="StockAgents Output")
            print(f"Discord response: {response.status_code}, {response.text}")
        else:
            print("Discord webhook URL not found in environment variables.")

    except Exception as e:
        print("Failing to send discord webhook", e)


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs"
    }
    try:
        StockAgents().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        StockAgents().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs"
    }
    try:
        StockAgents().crew().test(n_iterations=int(sys.argv[1]), openai_model_name=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")
