-- Enable pgvector extension in the main CareerPilot application database
CREATE EXTENSION IF NOT EXISTS vector;

-- Create a dedicated database for n8n workflow engine persistence,
-- separating workflow metadata from application data.
SELECT 'CREATE DATABASE n8n'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'n8n')\gexec
