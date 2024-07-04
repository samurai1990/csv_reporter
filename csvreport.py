import requests
import json
import time
import urllib3
from requests.auth import HTTPBasicAuth
import click
from datetime import datetime, timezone
import os


class KibanaClient:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    def __init__(self, query, time, filename,id):
        self.headers = {
            "Accept": "*/*",
            "User-Agent": "Thunder Client (https://www.thunderclient.com)",
            "kbn-xsrf": "true",
            "Content-Type": "application/json"
        }
        self.username = os.getenv("KIBANA_USERNAME")
        self.password = os.getenv("KIBANA_PASSWORD")
        self.kibana_host = os.getenv("KIBANA_HOST") 
        self.query = query
        self.time = time
        self.filename = filename
        self.id = id

    def request_post(self):
        # Get the current time in UTC
        now = datetime.now(timezone.utc)
        es_time_format = now.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

        try:
            
            reqUrl = "{}/api/reporting/generate/csv_searchsource".format(
                self.kibana_host)
            job_params = """(browserTimezone:Africa/Abidjan,columns:!(),objectType:search,searchSource:(fields:!((field:'*',include_unmapped:true)),filter:!((meta:(field:timestamp,index:{},params:()),query:(range:(timestamp:(format:strict_date_optional_time,gte:'{}',lte:'{}'))))),index:{},parent:(filter:!(),index:{},query:(language:kuery,query:'{}')),sort:!((timestamp:(order:desc))),trackTotalHits:!t),title:'9797',version:'8.3.14')""".format(self.id, self.time, es_time_format, self.id, self.id, self.query)
            payload = json.dumps({"jobParams": job_params})
            print(payload)
            response = requests.post(
                reqUrl, data=payload, headers=self.headers, verify=False, auth=HTTPBasicAuth(self.username, self.password))
            response_json = response.json()
            if response.status_code == 200:
                return response_json["job"]["id"]
        except Exception as e:
            return e

    def request_get(self, job_id):
        try:
            while True:
                reqUrl = "{}/api/reporting/jobs/download/{}".format(
                    self.kibana_host, job_id)
                response = requests.get(reqUrl, headers=self.headers, verify=False, auth=HTTPBasicAuth(
                    self.username, self.password))

                if response.status_code == 200:  # Assuming 200 means the job is done
                    with open(self.filename, 'w', newline='', encoding='utf-8') as file:
                        file.write(response.text)
                    print("Response written to CSV file.")
                    break
                else:
                    print("Job is still processing. Checking again in 5 seconds.")
                    time.sleep(5)
        except Exception as e:
            return e


@click.command()
@click.option('--query', prompt='Query', help='The query to run in Kibana.')
@click.option('--time', prompt='time', help='The time of the report.')
@click.option('--file', prompt='File', help='The file to save the response.')
@click.option('--id', prompt='id', help='The index pattern id')
def run(query, time, file,id):
    kibana_client = KibanaClient(query, time, file,id)
    job_id = kibana_client.request_post()
    if job_id:
        kibana_client.request_get(job_id)
    else:
        print("Failed to create the job.")


if __name__ == '__main__':
    run()





 