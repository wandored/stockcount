# Create a ubuntu base image with python 3
FROM ubuntu:24.04

# Set the working directory
WORKDIR /stockcount

ENV PATH="/opt/venv/bin:$PATH"

# Install the dependencies
COPY ./requirements.txt /stockcount/requirements.txt
COPY ./etc/config.json /etc/config.json
RUN apt-get update && apt-get install -y python3-venv python3-dev gcc libpq-dev \
    && python3 -m venv /opt/venv
RUN pip3 install --no-cache-dir --upgrade -r requirements.txt

# Copy the app
COPY . /stockcount

# start the server
CMD ["uvicorn", "run:asgi_app", "--host", "0.0.0.0", "--port", "80", "--reload", "--reload-include *.json"]
