from api import (
    KucoinAPI,
    HuobiGlobalAPI,
    MEXCAPI,
    GateIoAPI,
    BinanceAPI,
    OKXAPI,
    ByBitAPI,
)


k = KucoinAPI()
h = HuobiGlobalAPI()
m = MEXCAPI()
g = GateIoAPI()
b = BinanceAPI()
o = OKXAPI()
by = ByBitAPI()


symbols = [("ETH", "USDT"), ("BTC", "USDT"), ("XLM", "USDT"), ("GALAX", "USDT"), ("TRX", "USDT"), ("SOL", "USDT"), ("SHIB", "USDT"), ("SUI", "USDT")]

for symbol in symbols:
    print(f"Kucoin {symbol}", k.get_course(*symbol))
    print(f"HuobiGlobal {symbol}", h.get_course(*symbol))
    print(f"MEXC {symbol}", m.get_course(*symbol))
    print(f"GateIo {symbol}", g.get_course(*symbol))
    print(f"Binance {symbol}", b.get_course(*symbol))
    print(f"OKX {symbol}", o.get_course(*symbol))
    print(f"ByBit {symbol}", by.get_course(*symbol))



# print("Kucoin BTC-ETH", k.get_course("BTC", "ETH"))
# print("HuobiGlobal BTC-ETH", h.get_course("btc", "eth"))
# print("MEXC BTC-ETH", m.get_course("BTC", "ETH"))
# print("GateIo BTC-ETH", g.get_course("BTC", "ETH"))
