# Hangman Game with User Accounts

**Name:** Emir Sen
**Student ID:** 1013236
**University:** International Balkan University
**Department:** Computer Engineering

## Project Description

The purpose of my project is to create a website where users can play a game called Hangman. First, users need to register and log in to the website. After that, they can click the Play Game button and choose a difficulty level. The goal of the game is to guess the hidden word before running out of attempts. I developed this project using Python, Flask, SQLite, HTML, CSS and JavaScript. This game is designed for everyone who enjoys playing word games.

## Installation

1. Install Python.
2. Download the project from GitHub.
3. Open the project folder in the terminal.
4. Run `pip install -r requirements.txt`
5. Run `flask run`
6. Open http://127.0.0.1:5000 in your browser.

The database is created automatically when the application runs for the first time.

## Project Files

- `app.py` contains the main application, page routing and game logic.
- `helpers.py` contains helper functions and handles database operations.
- `schema.sql` creates the database tables.
- `seed.sql` adds the initial words to the database.
- `static/style.css` controls the appearance of the web pages.
- `static/game.js` draws the Hangman figure.
- `templates/` contains the HTML pages.
- `requirements.txt` lists the necessary Python packages.

## Design Decisions

I used Flask because it was required for the project and it makes web development easier.
I chose SQLite because it is easy to use and does not require a separate database server.
I used Bubble Sort to rank players by their number of wins.
I included three difficulty levels because they are common in games and allow players to choose a suitable challenge.

## Demo Video

Video link: https://youtu.be/3RgHtIbwF_E
