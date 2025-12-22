
CREATE TABLE IF NOT EXISTS tweets (
    id SERIAL PRIMARY KEY,
    tweet_text TEXT NOT NULL,
    airline VARCHAR(50) NOT NULL,
    predicted_sentiment VARCHAR(20) NOT NULL,
    confidence FLOAT NOT NULL,
    actual_sentiment VARCHAR(20),
    negativereason VARCHAR(100),
    tweet_created TIMESTAMP NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
