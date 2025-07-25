import React, { useState, useEffect } from 'react';
import { GoogleMap, useJsApiLoader, Marker, InfoWindow } from '@react-google-maps/api';
import { fetchIncidents } from '../services/api';

// Styles for the map container
const containerStyle = {
  width: '100%',
  height: '100%',
};

// Default center for the map (e.g., Bangalore, India)
const center = {
  lat: 12.9716,
  lng: 77.5946,
};

export default function MapComponent() {
  // `useJsApiLoader` is the recommended hook to load the Google Maps script
  const { isLoaded } = useJsApiLoader({
    id: 'google-map-script',
    googleMapsApiKey: process.env.REACT_APP_GOOGLE_MAPS_API_KEY,
  });

  const [incidents, setIncidents] = useState([]);
  const [selectedIncident, setSelectedIncident] = useState(null);

  // useEffect hook to fetch data when the component is first rendered
  useEffect(() => {
    fetchIncidents().then(data => {
      setIncidents(data);
    });
  }, []); // The empty dependency array [] means this runs only once

  // Show a loading message while the map script is loading
  if (!isLoaded) {
    return <div>Loading Map...</div>;
  }

  return (
    <GoogleMap
      mapContainerStyle={containerStyle}
      center={center}
      zoom={12} // A good zoom level to see a city overview
    >
      {/* Map through the incidents array to create a Marker for each one */}
      {incidents.map((incident) => (
        <Marker
          key={incident.id}
          position={incident.location}
          // When a marker is clicked, set it as the `selectedIncident`
          onClick={() => {
            setSelectedIncident(incident);
          }}
        />
      ))}

      {/* If an incident is selected, show an InfoWindow */}
      {selectedIncident && (
        <InfoWindow
          position={selectedIncident.location}
          // When the close button 'X' is clicked, clear the selection
          onCloseClick={() => {
            setSelectedIncident(null);
          }}
        >
          {/* Content inside the popup window */}
          <div>
            <h3 style={{ fontWeight: 'bold' }}>{selectedIncident.type}</h3>
            <p>{selectedIncident.description}</p>
          </div>
        </InfoWindow>
      )}
    </GoogleMap>
  );
}