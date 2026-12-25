from backend_lambda.core.database import get_connection
from backend_lambda.core.config import get_settings


settings = get_settings()

client = get_connection()

response = client.get_item(
    TableName=settings.backend_state_table_name,
    Key={
        "PK": {"S": "TEST#001"},
        "SK": {"S": "META"},
    },
    ConsistentRead=True,
)

item = response.get("Item")

if item:
    print("DynamoDB connected successfully!")
    print(item["name"]["S"])
else:
    print("Connected, but sample item not found.")