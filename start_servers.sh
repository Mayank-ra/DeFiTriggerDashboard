#!/bin/bash

python main.py &
PYTHON_PID=$!

npm run dev &
NODE_PID=$!

trap "kill $PYTHON_PID $NODE_PID; exit" SIGINT SIGTERM

wait
