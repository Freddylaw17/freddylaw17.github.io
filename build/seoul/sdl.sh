#!/bin/bash
# usage: sdl.sh OA-ID seq out
curl -s -m 300 -L -o "$3" -X POST "https://datafile.seoul.go.kr/bigfile/iot/inf/nio_download.do?&useCache=false" -d "infId=$1&seq=$2&infSeq=1" -H "Referer: https://data.seoul.go.kr/dataList/$1/F/1/datasetView.do"
file "$3"; ls -la "$3"
