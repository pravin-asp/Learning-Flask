#Docker file for creating the docker image to run the application.
FROM python:3.13.2
EXPOSE 5000
WORKDIR /app
COPY requirements.txt
RUN pip install -r requirements.txt
COPY . .
CMD ["flask", "run", "--host", "0.0.0.0"]
