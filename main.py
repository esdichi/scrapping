import asyncio
import re
from playwright.async_api import async_playwright

URL_OBJETIVO = "https://www.pccomponentes.com/ofertas-especiales" 
PRECIO_MAXIMO = 400.0  # Tu presupuesto

async def monitor_precios():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, slow_mo=500)
        
        # User agent para evitar que nos bloqueen a la primera
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        print(f"🚀 Entrando en: {URL_OBJETIVO}")
        
        try:
            await page.goto(URL_OBJETIVO, wait_until="domcontentloaded")
            
            # Esperamos a que los productos carguen
            await page.wait_for_selector(".product-card")
            
            # Pillamos todos los productos de la lista
            productos = await page.locator(".product-card").all()
            print(f"📦 Se han encontrado {len(productos)} productos. Analizando...")

            for i, producto in enumerate(productos[:10]): # Analizamos los 10 primeros
                try:
                    nombre = await producto.locator(".product-card__title").inner_text()
                    precio_raw = await producto.locator(".product-card__price-container").inner_text()
                
                    match = re.search(r"(\d+[\d.,]*)", precio_raw)
                    
                    if match:
                        precio_str = match.group(1).replace(",", ".")
                        precio_actual = float(precio_str)
                        
                        print(f"[{i+1}] {nombre[:40]}... | 💰 {precio_actual}€")

                        # Lógica de compra
                        if precio_actual <= PRECIO_MAXIMO:
                            print(f"🚨 ¡CHOLLO! {nombre} está a buen precio.")
                            await producto.highlight() # Efecto visual para el vídeo
                            # Aquí podrías añadir el await producto.locator("button").click()
                    
                except Exception as e:
                    print(f"⚠️ Error en producto {i}: {e}")
                    continue

        except Exception as e:
            print(f"❌ Error crítico en la navegación: {e}")
        
        finally:
            print("\n✅ Análisis finalizado. Cerrando navegador...")
            await asyncio.sleep(5) # Para que te dé tiempo a mostrar el resultado en el vídeo
            await browser.close()

if __name__ == "__main__":
    asyncio.run(monitor_precios())
