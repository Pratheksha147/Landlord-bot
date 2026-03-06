from nlp_engine import detect_event

message = "Paid rent 5000"

result = detect_event(message)

print("Detected Event:", result)