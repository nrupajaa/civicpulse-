
import React, { useState, useEffect } from 'react';
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
  useMap
} from 'react-leaflet';

import 'leaflet/dist/leaflet.css';
import { Shield } from 'lucide-react';

const FitMap = ({ locations }) => {
  const map = useMap();

  useEffect(() => {
    if (locations.length > 0) {
      const bounds = locations.map(p => [
        Number(p.lat),
        Number(p.lon)
      ]);

      map.fitBounds(bounds, {
        padding: [40, 40],
        maxZoom: 6
      });
    }
  }, [locations, map]);

  return null;
};

const MapView = ({ data }) => {
  const [mapData, setMapData] = useState([]);

  useEffect(() => {
    const fetchGeo = async () => {
      try {
        const response = await fetch(
          'http://localhost:5000/api/analytics/geospatial'
        );

        if (!response.ok) {
          throw new Error('Failed to fetch map data');
        }

        const result = await response.json();

        console.log('Total petitions:', result.length);

        const validLocations = result.filter(p => {
          const lat = Number(p.lat);
          const lon = Number(p.lon);

          return (
            p.lat !== null &&
            p.lon !== null &&
            p.lat !== '' &&
            p.lon !== '' &&
            Number.isFinite(lat) &&
            Number.isFinite(lon) &&
            lat >= -90 &&
            lat <= 90 &&
            lon >= -180 &&
            lon <= 180
          );
        });

        console.log('Valid locations:', validLocations.length);
        console.log('Map locations:', validLocations);

        setMapData(validLocations);

      } catch (err) {
        console.error('Error fetching map data:', err);
        setMapData([]);
      }
    };

    fetchGeo();
  }, []);

  return (
    <div style={{ position: 'relative', height: '100%' }}>

      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        zIndex: 1000,
        pointerEvents: 'none'
      }}>
        <h1 style={{
          fontSize: '28px',
          color: '#000000'
        }}>
          Geospatial Dashboard
        </h1>

        <p style={{
          color: '#000000',
          fontSize: '14px'
        }}>
          Live tracking of petitions across India.
        </p>
      </div>

      <div className="map-container" style={{
        position: 'relative',
        height: 'calc(100vh - 150px)'
      }}>

        <MapContainer
          center={[20.5, 78.9]}
          zoom={5}
          style={{
            height: '100%',
            width: '100%',
            background: 'var(--bg-primary)'
          }}
          zoomControl={false}
        >

          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          />

          <FitMap locations={mapData} />

          {mapData.map((p, index) => (
            <CircleMarker
              key={p.id || index}
              center={[
                Number(p.lat),
                Number(p.lon)
              ]}
              radius={8}
              fillColor="var(--accent-cyan)"
              color="#FFFFFF"
              weight={2}
              opacity={1}
              fillOpacity={0.8}
            >
              <Popup>
                <div style={{ padding: '5px' }}>
                  <strong>{p.title || 'Petition'}</strong>

                  <br />

                  Signatures: {p.current_signatures || 0}

                  <br />

                  Momentum: {p.momentum_score || 0}/hr
                </div>
              </Popup>
            </CircleMarker>
          ))}

        </MapContainer>

        <div className="glass-card" style={{
          position: 'absolute',
          top: '20px',
          right: '20px',
          zIndex: 1000,
          padding: '10px 15px',
          display: 'flex',
          alignItems: 'center',
          gap: '10px'
        }}>

          <Shield size={16} color="var(--accent-cyan)" />

          <span className="analytical-label" style={{
            fontSize: '11px',
            color: '#FFF'
          }}>
            Public Safety Vector
          </span>

        </div>

      </div>
    </div>
  );
};

export default MapView;
