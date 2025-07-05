vpc_config = {
    "cidr": "10.0.0.0/20"
}

subnets_config = [
    {"name": "public", "type": "PUBLIC"},
    {"name": "private", "type": "PRIVATE_WITH_NAT"},
]

api_gateway_config = {
    "rate-limit": 1,
    "burst-limit": 10,
    "limit": 100
}

lambda_config = {
    "model-id": "amazon.titan-text-express-v1"
}



