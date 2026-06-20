import requests

base = 'http://127.0.0.1:8000'
health = requests.get(base + '/health', timeout=10)
print('health_status=', health.status_code)
print(health.text)

payload = {
    'age': 30,
    'salary': 120000,
    'expenses': 40000,
    'savings': 20000,
    'investments': 300000,
    'debt': 50000,
}
resp = requests.post(base + '/api/v1/financial-freedom/calculate', json=payload, timeout=10)
print('calc_status=', resp.status_code)
print(resp.text)
