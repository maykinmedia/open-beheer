import { ptcClient } from "../../api/ptcClient";

export async function producttypenLoader() {
  return (await ptcClient.GET("/api/v2/producten/producttypen/")).data;
}
