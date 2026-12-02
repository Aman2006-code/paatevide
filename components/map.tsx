// Define a function to fetch marked locations

// Define a function to mark locations on the map


// Define a function to listen to add or edit or delete operations on map through clicks


// Define a function to send Add,Delete or Update operations to supabase




"use client";

import {
  MapContainer,
  TileLayer,
  GeoJSON,
  Marker,
  Popup,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";
import L from "leaflet";

import keralaData from "./state.json";

delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});



export default function Map() {

  const keralaBounds = [
    [8.0, 75],
    [12.9, 77.5],
  ];


  // Define how the cutout/border looks
  const boundaryStyle = {
    color: "#2563eb",   // Blue border line
    weight: 3,          // Border thickness
    fillColor: "#000",  // Fill color (optional)
    fillOpacity: 0.1,   // Slight tint inside the state
  };

  return (
    <MapContainer
      bounds={keralaBounds}
      maxBounds={keralaBounds}
      maxBoundsViscosity={1.0}
      minZoom={7}
      style={{ height: "500px", width: "100%", borderRadius: "8px" }}
    >
      <TileLayer
        attribution='&copy; OpenStreetMap'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      {/* Draws the Kerala shape on top of the tiles */}
      <GeoJSON
        data={keralaData}
        style={boundaryStyle}
      />
      <Marker position={[11.25, 75.78]}>
        <Popup>Kozhikode</Popup>
      </Marker>
    </MapContainer>
  );
}
