from api.kucoin import KucoinAPI
from api.huobiglobal import HuobiGlobalAPI
from api.mexc import MEXCAPI
from api.gateio import GateIoAPI
from api.binance import BinanceAPI
from api.okx import OKXAPI
from api.bybit import ByBitAPI

k = KucoinAPI("")
h = HuobiGlobalAPI("")
m = MEXCAPI("")
g = GateIoAPI("")
b = BinanceAPI("")
o = OKXAPI("")
by = ByBitAPI("")


print("Kucoin ETH-USDT", k.get_course("ETH", "USDT"))
print("HuobiGlobal ETH-USDT", h.get_course("eth", "usdt"))
print("MEXC ETH-USDT", m.get_course("ETH", "USDT"))
print("GateIo ETH-USDT", g.get_course("ETH", "USDT"))
print("Binance ETH-USDT", b.get_course("ETH", "USDT"))
print("OKX ETH-USDT", o.get_course("ETH", "USDT"))
print("ByBit ETH-USDT", by.get_course("ETH", "USDT"))


# print("Kucoin BTC-ETH", k.get_course("BTC", "ETH"))
# print("HuobiGlobal BTC-ETH", h.get_course("btc", "eth"))
# print("MEXC BTC-ETH", m.get_course("BTC", "ETH"))
# print("GateIo BTC-ETH", g.get_course("BTC", "ETH"))
