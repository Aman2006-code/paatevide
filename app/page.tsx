// Map api
// const api_key = process.env.geoapify_api_key;
// const place = 'Gokulam Galleria, Kozhikode';

// const response = await fetch(
//   `https://api.geoapify.com/v1/geocode/autocomplete?text=${encodeURIComponent(place)}&apiKey=${api_key}`
// );

// const result = await response.json();

// console.log(result);

// export default function Home() {
//   return <pre>{JSON.stringify(result, null, 2)}</pre>;
// }

"use client";
import dynamic from "next/dynamic";

const MapWithoutSSR = dynamic(() => import("@/components/map"), {
  ssr: false,
  loading: () => (
    <div style={{ height: "500px", width: "100%", backgroundColor: "#f3f4f6" }}>
      Loading Map...
    </div>
  ),
});

export default function Page() {
  return (
    <main style={{ padding: "2rem", maxWidth: "800px", margin: "0 auto" }}>
      <h1>KERALAM</h1>
      <MapWithoutSSR />
    </main>
  );
}
