-- Create user_preferences table for notification settings
CREATE TABLE IF NOT EXISTS user_preferences (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  webhooks JSONB DEFAULT '[]'::jsonb,
  discord_webhook TEXT,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);
