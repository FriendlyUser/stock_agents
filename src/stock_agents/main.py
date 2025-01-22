#!/usr/bin/env python
import sys
import warnings
import os
import tempfile
import requests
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
    alerts = os.getenv('ALERTS', 'do nothing here')

    inputs = {
        'alerts': alerts
    }
    result = StockAgents().crew().kickoff(inputs=inputs)
    print("what is output_content", result)
    try:
        output_content = str(result) if result is not None else "No output returned by StockAgents."

        with open('output.txt', 'w') as fp:
            fp.write(output_content.encode('utf-8'))
        print("Are you getting here")
        # Send the file to Discord via webhook
        webhook_url = os.getenv('DISCORD_WEBHOOK')
        if webhook_url:
            response = send_file_to_discord(output_file, webhook_url, message="StockAgents Output")
            print(f"Discord response: {response.status_code}, {response.text}")
        else:
            print("Discord webhook URL not found in environment variables.")

    except Exception as e:
        print("result", result)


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
