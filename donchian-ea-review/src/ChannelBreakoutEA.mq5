//+------------------------------------------------------------------+
//|                                            ChannelBreakoutEA.mq5 |
//| Donchian channel breakout with EMA trend filter, ATR stop,       |
//| ATR trailing stop on bar close, break-even and risk-% sizing.    |
//+------------------------------------------------------------------+
#property copyright "alikantar"
#property link      "https://www.mql5.com/en/users/alikantar"
#property version   "1.00"
#property description "Enters when a bar closes beyond the highest high / lowest low of the previous N bars."
#property description "Optional EMA trend filter. Stop = k x ATR, trailing = m x ATR from the bar close."
#property description "Break-even after +R. Lot size from risk % of balance. One position per symbol and magic."

#include <Trade\Trade.mqh>

input int      InpChannel   = 20;     // Channel length (bars)
input bool     InpUseEMA    = true;   // Use EMA trend filter
input int      InpEMA       = 200;    // EMA period
input int      InpATR       = 14;     // ATR period
input double   InpStopATR   = 1.5;    // Initial stop, x ATR
input double   InpTrailATR  = 3.0;    // Trailing stop, x ATR (0 = off)
input double   InpBE_R      = 1.0;    // Move stop to break-even after +R (0 = off)
input double   InpRiskPct   = 0.5;    // Risk per trade, % of balance
input ulong    InpMagic     = 260110; // Magic number
input bool     InpLongs     = true;   // Allow long trades
input bool     InpShorts    = true;   // Allow short trades

CTrade   trade;
int      hATR = INVALID_HANDLE, hEMA = INVALID_HANDLE;
datetime lastBar = 0;

//+------------------------------------------------------------------+
int OnInit()
  {
   if(InpChannel < 2 || InpATR < 1 || InpEMA < 1 || InpStopATR <= 0 || InpRiskPct <= 0)
      return(INIT_PARAMETERS_INCORRECT);
   hATR = iATR(_Symbol, _Period, InpATR);
   hEMA = iMA(_Symbol, _Period, InpEMA, 0, MODE_EMA, PRICE_CLOSE);
   if(hATR == INVALID_HANDLE || hEMA == INVALID_HANDLE)
      return(INIT_FAILED);
   trade.SetExpertMagicNumber(InpMagic);
   return(INIT_SUCCEEDED);
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   if(hATR != INVALID_HANDLE) IndicatorRelease(hATR);
   if(hEMA != INVALID_HANDLE) IndicatorRelease(hEMA);
  }

//+------------------------------------------------------------------+
//| Value of indicator buffer 0 at the given shift                   |
//+------------------------------------------------------------------+
double Buf(const int h, const int shift)
  {
   double v[];
   if(CopyBuffer(h, 0, shift, 1, v) != 1) return(EMPTY_VALUE);
   return(v[0]);
  }

//+------------------------------------------------------------------+
//| Lot size so that the loss at the stop equals InpRiskPct          |
//+------------------------------------------------------------------+
double LotsByRisk(const double stopDist)
  {
   double tickVal  = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   double tickSize = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   double step     = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double vmin     = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double vmax     = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   if(tickVal <= 0 || tickSize <= 0 || stopDist <= 0 || step <= 0) return(0.0);
   double riskMoney = AccountInfoDouble(ACCOUNT_BALANCE) * InpRiskPct / 100.0;
   double lots = riskMoney / (stopDist / tickSize * tickVal);
   lots = MathFloor(lots / step) * step;              // round down only: risk never exceeds the setting
   if(lots < vmin) return(0.0);                       // below minimum volume: skip the trade
   return(MathMin(lots, vmax));
  }

//+------------------------------------------------------------------+
//| Finds this EA's position on the current symbol                   |
//+------------------------------------------------------------------+
bool HasPosition(long &type, double &openPrice, double &sl, ulong &ticket)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !PositionSelectByTicket(t)) continue;
      if(PositionGetString(POSITION_SYMBOL) != _Symbol || (ulong)PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      type      = PositionGetInteger(POSITION_TYPE);
      openPrice = PositionGetDouble(POSITION_PRICE_OPEN);
      sl        = PositionGetDouble(POSITION_SL);
      ticket    = t;
      return(true);
     }
   return(false);
  }

//+------------------------------------------------------------------+
void OnTick()
  {
   datetime bar = iTime(_Symbol, _Period, 0);
   if(bar == lastBar) return;                         // once per new bar, using the closed bar
   lastBar = bar;

   double atr = Buf(hATR, 1);
   if(atr == EMPTY_VALUE || atr <= 0) return;
   double close1 = iClose(_Symbol, _Period, 1);
   int hiIdx = iHighest(_Symbol, _Period, MODE_HIGH, InpChannel, 2);
   int loIdx = iLowest(_Symbol, _Period, MODE_LOW, InpChannel, 2);
   if(hiIdx < 0 || loIdx < 0) return;
   double chHigh = iHigh(_Symbol, _Period, hiIdx);
   double chLow  = iLow(_Symbol, _Period, loIdx);
   double ema    = Buf(hEMA, 1);
   int    digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double risk   = InpStopATR * atr;                  // 1R used for break-even (survives restarts)

   long type; double openPrice, sl; ulong ticket;
   if(HasPosition(type, openPrice, sl, ticket))
     {
      // manage the open position: the stop only moves in the trade's favour
      double newSL = sl;
      if(type == POSITION_TYPE_BUY)
        {
         if(InpBE_R > 0 && close1 - openPrice >= InpBE_R * risk) newSL = MathMax(newSL, openPrice);
         if(InpTrailATR > 0) newSL = MathMax(newSL, close1 - InpTrailATR * atr);
         if(newSL > sl + _Point) trade.PositionModify(ticket, NormalizeDouble(newSL, digits), 0);
        }
      else
        {
         if(InpBE_R > 0 && openPrice - close1 >= InpBE_R * risk) newSL = (sl == 0 ? openPrice : MathMin(newSL, openPrice));
         if(InpTrailATR > 0) newSL = (newSL == 0 ? close1 + InpTrailATR * atr : MathMin(newSL, close1 + InpTrailATR * atr));
         if(sl == 0 || newSL < sl - _Point) trade.PositionModify(ticket, NormalizeDouble(newSL, digits), 0);
        }
      return;
     }

   bool trendUp = !InpUseEMA || (ema != EMPTY_VALUE && close1 > ema);
   bool trendDn = !InpUseEMA || (ema != EMPTY_VALUE && close1 < ema);

   if(InpLongs && close1 > chHigh && trendUp)
     {
      double ask  = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      double lots = LotsByRisk(risk);
      if(lots > 0) trade.Buy(lots, _Symbol, ask, NormalizeDouble(ask - risk, digits), 0, "breakout long");
     }
   else if(InpShorts && close1 < chLow && trendDn)
     {
      double bid  = SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double lots = LotsByRisk(risk);
      if(lots > 0) trade.Sell(lots, _Symbol, bid, NormalizeDouble(bid + risk, digits), 0, "breakout short");
     }
  }
//+------------------------------------------------------------------+
