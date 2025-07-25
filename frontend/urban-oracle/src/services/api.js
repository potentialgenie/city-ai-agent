// This file simulates calls to your backend.
// In a real application, you would replace these with actual HTTP requests or Firebase SDK calls.

const mockIncidents = [
  { 
    id: 1, 
    type: 'Flood', 
    location: { lat: 12.9279, lng: 77.6271 }, // HSR Layout, Bangalore
    description: "Heavy water logging near HSR Layout BDA Complex. Our model predicts this will clear in 40 min." 
  },
  { 
    id: 2, 
    type: 'Traffic', 
    location: { lat: 12.9716, lng: 77.5946 }, // MG Road, Bangalore
    description: "Massive pile-up on MG Road due to an accident. Consider alternate routes." 
  },
  { 
    id: 3, 
    type: 'Event', 
    location: { lat: 12.9345, lng: 77.6193 }, // Koramangala, Bangalore
    description: "Live concert at Koramangala Indoor Stadium. Expect high footfall and traffic delays after 6 PM." 
  },
  {
    id: 4,
    type: 'Power Cut',
    location: { lat: 12.9141, lng: 77.6369 }, // Bellandur, Bangalore
    description: "Unscheduled power cut reported in Bellandur. Authorities have been notified. ETA for resolution is 2 hours."
  }
];

/**
 * Simulates fetching all current city incidents from Firestore.
 * Returns a Promise that resolves with the mock data after a short delay.
 */
export const fetchIncidents = async () => {
  console.log("API: Fetching incidents...");
  await new Promise(res => setTimeout(res, 500)); // Simulate network delay
  return mockIncidents;
};

/**
 * Simulates asking a question to the Gemini-powered agent.
 * Returns a Promise that resolves with a canned response based on the query.
 */
export const askChatbot = async (query) => {
  console.log(`API: Sending query to chatbot: "${query}"`);
  await new Promise(res => setTimeout(res, 1000)); // Simulate AI thinking time
  
  const lowerQuery = query.toLowerCase();

  if (lowerQuery.includes("koramangala")) {
    return "Traffic in Koramangala is currently moderate, but there's a live concert planned for this evening. I'd advise leaving 15 minutes early if you're heading that way after 6 PM.";
  } else if (lowerQuery.includes("hsr")) {
    return "There's a report of water logging in HSR Layout, but our predictive model indicates it should clear in the next 40 minutes. I've already nudged the civic authorities.";
  } else if (lowerQuery.includes("traffic")) {
    return "There is heavy traffic reported on MG Road due to an accident. Water logging is also causing slowdowns in HSR Layout. I can suggest an alternate route if you tell me your destination.";
  } else {
    return "I can provide real-time updates on traffic, events, power cuts, and other city conditions. Try asking about a specific location, like 'What's up in Marathahalli?'";
  }
};

/**
 * Simulates submitting a new incident report from the user.
 * Returns a Promise that resolves with a success object.
 */
export const submitIncident = async (incidentData) => {
  console.log("API: Submitting new incident:", incidentData);
  await new Promise(res => setTimeout(res, 700)); // Simulate upload/processing time
  
  // In a real app, this would upload the image to Firebase Storage 
  // and create a new document in Firestore, which would then trigger
  // your Cloud Function for analysis.
  
  return { success: true, message: "Thank you! Your report has been submitted for verification." };
};