import logging
import json
from orchestrator import Orchestrator

def setup_logging():
    logging.basicConfig(
        filename='logs/run_trace.log',
        level=logging.INFO,
        format='%(asctime)s | %(name)s | %(levelname)s | %(message)s'
    )
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(name)s | %(levelname)s | %(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)

def main():
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting War Room Simulation")
    
    orchestrator = Orchestrator()
    result = orchestrator.run_workflow()
    
    # Save output
    with open('outputs/final_decision.json', 'w') as f:
        json.dump(result, f, indent=2)
    
    logger.info("Decision saved to outputs/final_decision.json")
    print("War Room Decision:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()