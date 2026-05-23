import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 10,
  duration: "30s",
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<500"],
  },
};

const BASE_URL = "http://127.0.0.1:8000";
const TOKEN = __ENV.TOKEN;

export default function () {
  const payload = JSON.stringify({
    url: "http://192.168.1.10/login/verify-password",
  });

  const params = {
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${TOKEN}`,
    },
  };

  const response = http.post(`${BASE_URL}/url/check`, payload, params);

  check(response, {
    "status is 200": (r) => r.status === 200,
    "response has classification": (r) =>
      r.json("classification") === "DANGEROUS",
  });

  sleep(1);
}