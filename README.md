# csvreport


## Installation
pip install -r requirements.txt


```bash
pip install csvreport 
```
## Usage
plese set environment variables  in .env file

```
export KIBANA_USERNAME="KIBANA_USERNAME"
export KIBANA_PASSWORD="KIBANA_PASSWORD"
export KIBANA_HOST="https://192.168.1.1:45601"
```
and run command: source .env

## run
``` 
python3 csvreport.py --query "country_code :CN  and _id:vD_be5AB0JhCyBmtM1qp" --time "2023-07-03T00:00:00.100Z" --file "response.csv"  --id "c8749220-2950-11ef-b99a-85d915c7490e"
```