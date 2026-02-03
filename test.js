import fetch from 'node-fetch';

const SUPABASE_URL = 'https://vrdpkzgarwtqmyhvifsl.supabase.co';
const SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZyZHBremdhcnd0cW15aHZpZnNsIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjEyMjgyNzksImV4cCI6MjA3NjgwNDI3OX0.Y09iVMLWFjU-wW6JTa-3FjhQp6bCY5nr78VXYo1hGGU';

async function testSupabase() {
  try {
    const response = await fetch(`${SUPABASE_URL}/rest/v1/`, {
      headers: {
        apikey: SUPABASE_KEY,
        Authorization: `Bearer ${SUPABASE_KEY}`
      }
    });

    console.log('Status:', response.status);
    const data = await response.text();
    console.log('Response:', data);
  } catch (error) {
    console.error('Error connecting to Supabase:', error.message);
  }
}

testSupabase();
