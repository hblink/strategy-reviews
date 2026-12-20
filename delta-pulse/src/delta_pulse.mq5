//+------------------------------------------------------------------+
//| Delta Pulse [AlgoNexta]                                           |
//| Buy / sell pressure per bar (delta), a session cumulative delta,  |
//| delta divergence at confirmed price swings and delta thrust bars. |
//|                                                                    |
//| HOW DELTA IS MEASURED (stated honestly). Spot charts carry TICK   |
//| volume (number of price changes), not traded volume and not the   |
//| bid / ask split, so every delta here is an ESTIMATE of order flow.|
//|  1. Where 1-minute history covers a chart bar: delta = sum of the |
//|     tick volume of its M1 bars, each signed by that minute's      |
//|     direction (close against open; a flat minute is shared by     |
//|     where it closed in its range).                                 |
//|  2. Where no M1 history exists (older bars, M1 charts): the bar's |
//|     own shape, buy volume = tick volume x (close-low)/(high-low), |
//|     a flat bar is half / half.                                     |
//| The dashboard shows which source is in use; blocks of method 2    |
//| are drawn fainter. Signals on closed bars only. Free and open.    |
//+------------------------------------------------------------------+
#property copyright   "AlgoNexta"
#property link        "https://algonexta.com"
#property version     "1.00"
#property description "Bar delta from M1 tick volume (or the bar shape), session cumulative delta,"
#property description "delta divergence at confirmed swings and delta thrust bars, validation gates,"
#property description "a full trade plan with three targets, lot size and on-chart statistics. No repaint."
#property indicator_chart_window
#property indicator_buffers 13
#property indicator_plots   5

#define AN_NAME "Delta Pulse"
#define AN_CODE "M21"

input group "Engine: delta pulse"
input int    InpSwingBars = 4;     // Swing size (bars each side, 2..10)
input int    InpConfirm   = 3;     // Bars allowed for the confirming close (1..10)
input int    InpMaxGap    = 60;    // Longest distance between the two swings (bars, 10..300)
input bool   InpUseThrust = true;  // Delta thrust signals
input double InpThrustSig = 2.5;   // Thrust size (standard deviations, 1.0 or more)
input int    InpM1Cover   = 300;   // M1 history to request (chart bars, 0 = as loaded)
input int    InpBlocks    = 150;   // Delta blocks shown (bars, 0..300)
input int    InpDivShown  = 8;     // Divergence lines shown (0..20)

#define AN_PUBLIC
//--- AlgoNexta kit (shared by the whole series) ---
//+------------------------------------------------------------------+
//| AlgoNexta indicator kit 1.00                                      |
//| Shared by every indicator of the AlgoNexta free MT5 series.       |
//|                                                                    |
//| What the kit does for an engine:                                   |
//|  1. Runs the engine on CLOSED bars only (no repaint).              |
//|  2. Validates every raw signal through gates and gives it a score. |
//|  3. Builds a trade plan: entry, stop, three targets, lot size.     |
//|  4. Follows every plan bar by bar and keeps honest statistics.     |
//|  5. Draws the plan zones, the dashboard and the on-chart buttons.  |
//|  6. Sends alerts and fills buffers that an Expert Advisor can read.|
//|                                                                    |
//| The engine file must define:                                       |
//|   #define AN_NAME "..."   #define AN_CODE "M01"                    |
//|   void Engine_Init();  void Engine_Reset();                        |
//|   void Engine_Bar(const int i,const datetime &time[],              |
//|        const double &open[],const double &high[],                  |
//|        const double &low[],const double &close[],                  |
//|        const long &volume[]);                                      |
//|   void Engine_Draw();                                              |
//| Kit buffers use indexes 0..4, the engine starts at index 5.        |
//+------------------------------------------------------------------+
#ifndef AN_KIT_MQH
#define AN_KIT_MQH

#define AN_KIT_VERSION "1.00"
#define AN_WARM        120
#define AN_MAX_REJ     40

enum AN_THEME
  {
   AN_THEME_AUTO=0,   // Auto (follow the chart background)
   AN_THEME_DARK=1,   // Dark
   AN_THEME_LIGHT=2   // Light
  };
enum AN_STOPMODE
  {
   AN_STOP_STRUCT=0,  // Structure level + ATR buffer
   AN_STOP_ATR=1      // ATR multiple from entry
  };
enum AN_CORNER
  {
   AN_TL=0,           // Top left
   AN_TR=1,           // Top right
   AN_BL=2,           // Bottom left
   AN_BR=3            // Bottom right
  };
enum AN_GRADE
  {
   AN_G_C=50,         // C and better (score 50+)
   AN_G_B=65,         // B and better (score 65+)
   AN_G_A=80          // A only (score 80+)
  };

//--- per-indicator defaults: an engine may #define these before it includes the kit
#ifndef AN_DEF_GRADE
#define AN_DEF_GRADE AN_G_C
#endif
#ifndef AN_DEF_STRICT
#define AN_DEF_STRICT false
#endif
#ifndef AN_DEF_ROOM
#define AN_DEF_ROOM false
#endif
#ifndef AN_DEF_CLOSE
#define AN_DEF_CLOSE false
#endif
input group "Validation gates"
input bool            InpUseHTF     = true;          // Higher-timeframe trend gate
input ENUM_TIMEFRAMES InpHTF        = PERIOD_H4;     // Higher timeframe
input int             InpHTFLen     = 50;            // Higher-timeframe EMA length
input bool            InpUseVol     = true;          // Volatility gate (ATR against its own average)
input double          InpVolMin     = 0.60;          // Lowest ATR ratio allowed
input double          InpVolMax     = 2.80;          // Highest ATR ratio allowed
input bool            InpUseSession = false;         // Session gate (server time)
input int             InpSessStart  = 7;             // Session start hour
input int             InpSessEnd    = 20;            // Session end hour
input AN_GRADE        InpMinGrade   = AN_DEF_GRADE;  // Lowest grade to show
input bool            InpStrict     = AN_DEF_STRICT; // Skip signals while the higher timeframe is flat
input bool            InpNeedRoom   = AN_DEF_ROOM;   // Skip signals with a level before target 1
input bool            InpNeedClose  = AN_DEF_CLOSE;  // Skip signals whose candle does not close strongly
input int             InpCooldown   = 3;             // Bars to wait after a plan ends
input bool            InpFlip       = true;          // An opposite signal closes the open plan

input group "Trade plan and risk"
input AN_STOPMODE     InpStopMode   = AN_STOP_STRUCT;// Stop placement
input int             InpAtrLen     = 14;            // ATR length
input double          InpAtrStop    = 1.5;           // ATR multiple (ATR mode and fallback)
input double          InpAtrBuf     = 0.25;          // ATR buffer beyond the structure level
input double          InpMaxStopAtr = 4.0;           // Skip the signal if the stop is wider than this many ATR
input double          InpTP1        = 1.0;           // Target 1 in R
input double          InpTP2        = 2.0;           // Target 2 in R
input double          InpTP3        = 3.0;           // Target 3 in R
input bool            InpBE         = true;          // After target 1 move the stop to entry, after target 2 to target 1
input int             InpMaxBars    = 80;            // Time stop: close the plan after this many bars
input double          InpRiskPct    = 1.0;           // Risk per trade, % of account
input double          InpAccount    = 0.0;           // Account size for lot size (0 = live balance)
input double          InpDayLossPct = 4.0;           // Daily loss guard, % (0 = off)

input group "Display"
input AN_THEME        InpTheme      = AN_THEME_AUTO; // Colour theme
input bool            InpStyleChart = false;         // Apply the AlgoNexta chart style (changes chart colours)
input int             InpHistory    = 5000;          // Bars of history to analyse
input int             InpShowPlans  = 4;             // Past plans kept on the chart
input bool            InpShowReject = true;          // Mark signals that failed validation
input bool            InpShowPanel  = true;          // Dashboard
input AN_CORNER       InpCorner     = AN_TR;         // Dashboard corner
input int             InpFontSize   = 9;             // Dashboard font size

input group "Alerts"
input bool            InpAlertPopup = true;          // Popup alert on a new plan
input bool            InpAlertPush  = false;         // Push notification
input bool            InpAlertMail  = false;         // Email
input bool            InpAlertHits  = false;         // Also alert on target and stop hits

//--- one trade plan
struct AN_Plan
  {
   datetime          t0;       // signal bar time
   datetime          t1;       // end time
   datetime          tHit[3];  // time each target was reached
   int               bar0;     // signal bar index
   int               dir;      // +1 long, -1 short
   double            entry;
   double            sl0;      // first stop
   double            sl;       // current stop
   double            risk;     // price distance entry to first stop
   double            tp[3];
   int               score;
   int               hits;     // targets reached
   bool              open;
   int               why;      // 0 open 1 stop 2 protected stop 3 all targets 4 time 5 flip
   double            rReal;    // realised R
   double            r;        // total R (marked to the last close while open)
   double            pEnd;
   int               bars;
   string            tag;
   string            gates;
  };

struct AN_Rej
  {
   datetime          t;
   double            p;
   int               dir;
   string            why;
  };

//--- kit buffers (indexes 0..4)
double AN_bBuy[],AN_bSell[],AN_bStop[],AN_bTp1[],AN_bScore[];
//--- working series
double AN_atr[],AN_atrAvg[];
int    AN_htf[];
//--- plans
AN_Plan AN_plans[];
int     AN_nPlans=0;
AN_Rej  AN_rej[];
int     AN_nRej=0;
//--- state
string   AN_pref="";
int      AN_done=-1;
datetime AN_doneTime=0;
bool     AN_fresh=true;
int      AN_tries=0;
int      AN_hHtf=INVALID_HANDLE;
int      AN_htfOff=1;
int      AN_hFast[4],AN_hSlow[4];
ENUM_TIMEFRAMES AN_mtf[4]={PERIOD_M15,PERIOD_H1,PERIOD_H4,PERIOD_D1};
int      AN_mtfDir[4];
int      AN_raw=0,AN_passed=0;
int      AN_lastEnd=-100000;
int      AN_guardDay=0;
double   AN_guardR=0;
int      AN_guardHits=0;
bool     AN_dirty=true;
uint     AN_lastPaint=0;
int      AN_alertBar=-1;
//--- current bar cache (valid inside Engine_Bar)
int      AN_i=0;
datetime AN_t=0;
double   AN_o=0,AN_h=0,AN_l=0,AN_c=0;
double   AN_roomHi=0,AN_roomLo=0;
datetime AN_lastTime=0;
double   AN_lastClose=0;
int      AN_drawFrom=0;
//--- user toggles (on-chart buttons)
bool     AN_uiPanel=true,AN_uiPlans=true,AN_uiClean=false;
//--- engine rows in the dashboard
string   AN_exL[4],AN_exV[4];
color    AN_exC[4];
string   AN_mL[8],AN_mV[8];
double   AN_mF[8];
color    AN_mC[8];
bool     AN_mS[8];
//--- live gates
int      AN_gHtf=0;
double   AN_gVol=1.0;
bool     AN_gSess=true;
//--- palette
color AN_cBg,AN_cPanel,AN_cBorder,AN_cText,AN_cMuted,AN_cBull,AN_cBear,AN_cAccent,AN_cWarn,AN_cNeutral;
bool  AN_dark=true;
//--- statistics
//--- test bench hook: the AlgoNexta Lab EA may set these terminal variables for a test run (normal use: not set)
datetime AN_fromTime=0;
#ifdef AN_PUBLIC
bool AN_Rule(const int bit,const bool fallback){ return(fallback); }
int AN_LabInt(const string name,const int fallback){ return(fallback); }
#else
bool AN_Rule(const int bit,const bool fallback){ if(GlobalVariableCheck("AN_LAB_RULES")) return((((int)GlobalVariableGet("AN_LAB_RULES"))&bit)!=0); return(fallback); }
int AN_LabInt(const string name,const int fallback)
  {
   if(GlobalVariableCheck(name)) return((int)GlobalVariableGet(name));
   return(fallback);
  }
#endif
//--- targets in R and break-even switch (the bench can try other exit plans with AN_LAB_EXIT)
double AN_TpR(const int q)
  {
   double t[3]; t[0]=InpTP1; t[1]=InpTP2; t[2]=InpTP3;
   int x=AN_LabInt("AN_LAB_EXIT",0);
   if(x==2) return(t[q]*1.5);
   if(x==3) { double c[3]; c[0]=0.75; c[1]=1.5; c[2]=2.5; return(c[q]); }
   return(t[q]);
  }
bool AN_BeOn() { return(AN_LabInt("AN_LAB_EXIT",0)==1?false:InpBE); }
int    AN_sN=0,AN_sWin=0,AN_sTp1=0,AN_sStreak=0;
double AN_sNet=0,AN_sAvg=0,AN_sPF=0,AN_sDD=0,AN_sBest=0;

//+------------------------------------------------------------------+
//| Colour helpers                                                    |
//+------------------------------------------------------------------+
color AN_Blend(const color a,const color b,const double wa)
  {
   int ar=a&0xFF,ag=(a>>8)&0xFF,ab=(a>>16)&0xFF;
   int br=b&0xFF,bg=(b>>8)&0xFF,bb=(b>>16)&0xFF;
   int r=(int)MathRound(ar*wa+br*(1.0-wa));
   int g=(int)MathRound(ag*wa+bg*(1.0-wa));
   int bl=(int)MathRound(ab*wa+bb*(1.0-wa));
   return((color)(r|(g<<8)|(bl<<16)));
  }
//--- soft tint of a colour over the chart background (wa = strength 0..1)
color AN_Tint(const color c,const double wa) { return(AN_Blend(c,AN_cBg,wa)); }

void AN_Palette()
  {
   color bg=(color)ChartGetInteger(0,CHART_COLOR_BACKGROUND);
   if(InpStyleChart)
     {
      bg=(InpTheme==AN_THEME_LIGHT)?C'250,251,252':C'13,18,26';
      bool lt=(InpTheme==AN_THEME_LIGHT);
      ChartSetInteger(0,CHART_COLOR_BACKGROUND,bg);
      ChartSetInteger(0,CHART_COLOR_FOREGROUND,lt?C'60,72,88':C'150,162,178');
      ChartSetInteger(0,CHART_COLOR_GRID,lt?C'236,239,243':C'22,29,40');
      ChartSetInteger(0,CHART_COLOR_CANDLE_BULL,C'38,166,154');
      ChartSetInteger(0,CHART_COLOR_CHART_UP,C'38,166,154');
      ChartSetInteger(0,CHART_COLOR_CANDLE_BEAR,C'239,83,80');
      ChartSetInteger(0,CHART_COLOR_CHART_DOWN,C'239,83,80');
      ChartSetInteger(0,CHART_COLOR_CHART_LINE,lt?C'60,72,88':C'150,162,178');
      ChartSetInteger(0,CHART_SHOW_GRID,false);
      ChartSetInteger(0,CHART_MODE,CHART_CANDLES);
      ChartSetInteger(0,CHART_SHIFT,true);
     }
   int lum=(int)(((bg&0xFF)*299+((bg>>8)&0xFF)*587+((bg>>16)&0xFF)*114)/1000);
   AN_dark=(InpTheme==AN_THEME_AUTO)?(lum<128):(InpTheme==AN_THEME_DARK);
   AN_cBg=bg;
   if(AN_dark)
     {
      AN_cPanel=C'18,25,36'; AN_cBorder=C'42,54,72'; AN_cText=C'226,232,240'; AN_cMuted=C'128,142,160';
      AN_cBull=C'38,198,170'; AN_cBear=C'255,99,110'; AN_cAccent=C'86,156,255'; AN_cWarn=C'245,184,76'; AN_cNeutral=C'110,122,140';
     }
   else
     {
      AN_cPanel=C'255,255,255'; AN_cBorder=C'214,221,230'; AN_cText=C'22,32,46'; AN_cMuted=C'104,116,132';
      AN_cBull=C'14,140,120'; AN_cBear=C'206,52,66'; AN_cAccent=C'36,99,199'; AN_cWarn=C'176,120,0'; AN_cNeutral=C'140,150,164';
     }
  }

//+------------------------------------------------------------------+
//| Object helpers (engine objects: use AN_Box, AN_Seg, AN_Text, ...) |
//+------------------------------------------------------------------+
void AN_ObjBase(const string n,const bool back)
  {
   ObjectSetInteger(0,n,OBJPROP_BACK,back);
   ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,n,OBJPROP_SELECTED,false);
   ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
  }
void AN_RawBox(const string n,datetime t1,double p1,datetime t2,double p2,color c,bool fill,const string tip="")
  {
   if(ObjectFind(0,n)<0) ObjectCreate(0,n,OBJ_RECTANGLE,0,t1,p1,t2,p2);
   ObjectSetInteger(0,n,OBJPROP_TIME,0,t1); ObjectSetDouble(0,n,OBJPROP_PRICE,0,p1);
   ObjectSetInteger(0,n,OBJPROP_TIME,1,t2); ObjectSetDouble(0,n,OBJPROP_PRICE,1,p2);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
   ObjectSetInteger(0,n,OBJPROP_FILL,fill);
   ObjectSetInteger(0,n,OBJPROP_WIDTH,1);
   ObjectSetString(0,n,OBJPROP_TOOLTIP,tip==""?"\n":tip);
   AN_ObjBase(n,true);
  }
void AN_RawSeg(const string n,datetime t1,double p1,datetime t2,double p2,color c,int width,ENUM_LINE_STYLE st,const string tip="")
  {
   if(ObjectFind(0,n)<0) ObjectCreate(0,n,OBJ_TREND,0,t1,p1,t2,p2);
   ObjectSetInteger(0,n,OBJPROP_TIME,0,t1); ObjectSetDouble(0,n,OBJPROP_PRICE,0,p1);
   ObjectSetInteger(0,n,OBJPROP_TIME,1,t2); ObjectSetDouble(0,n,OBJPROP_PRICE,1,p2);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
   ObjectSetInteger(0,n,OBJPROP_WIDTH,width);
   ObjectSetInteger(0,n,OBJPROP_STYLE,st);
   ObjectSetInteger(0,n,OBJPROP_RAY_RIGHT,false);
   ObjectSetInteger(0,n,OBJPROP_RAY_LEFT,false);
   ObjectSetString(0,n,OBJPROP_TOOLTIP,tip==""?"\n":tip);
   AN_ObjBase(n,false);
  }
void AN_RawText(const string n,datetime t,double p,const string txt,color c,int size,ENUM_ANCHOR_POINT anchor,const string font="Segoe UI",const string tip="")
  {
   if(ObjectFind(0,n)<0) ObjectCreate(0,n,OBJ_TEXT,0,t,p);
   ObjectSetInteger(0,n,OBJPROP_TIME,0,t); ObjectSetDouble(0,n,OBJPROP_PRICE,0,p);
   ObjectSetString(0,n,OBJPROP_TEXT,txt);
   ObjectSetString(0,n,OBJPROP_FONT,font);
   ObjectSetInteger(0,n,OBJPROP_FONTSIZE,size);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
   ObjectSetInteger(0,n,OBJPROP_ANCHOR,anchor);
   ObjectSetString(0,n,OBJPROP_TOOLTIP,tip==""?"\n":tip);
   AN_ObjBase(n,false);
  }
//--- public engine helpers: the id is made unique with the indicator prefix
void AN_Box(const string id,datetime t1,double p1,datetime t2,double p2,color c,bool fill=true,const string tip="")
  { AN_RawBox(AN_pref+"E_"+id,t1,p1,t2,p2,c,fill,tip); }
void AN_Seg(const string id,datetime t1,double p1,datetime t2,double p2,color c,int width=1,ENUM_LINE_STYLE st=STYLE_SOLID,const string tip="")
  { AN_RawSeg(AN_pref+"E_"+id,t1,p1,t2,p2,c,width,st,tip); }
void AN_Text(const string id,datetime t,double p,const string txt,color c,int size=8,ENUM_ANCHOR_POINT anchor=ANCHOR_LEFT,const string tip="")
  { AN_RawText(AN_pref+"E_"+id,t,p,txt,c,size,anchor,"Segoe UI",tip); }
//--- Wingdings symbol (159 dot, 108 big dot, 110 square, 116 diamond, 233 up, 234 down, 251 cross, 252 check, 171 star)
void AN_Icon(const string id,datetime t,double p,int code,color c,int size=10,ENUM_ANCHOR_POINT anchor=ANCHOR_CENTER,const string tip="")
  { AN_RawText(AN_pref+"E_"+id,t,p,CharToString((uchar)code),c,size,anchor,"Wingdings",tip); }
void AN_Erase(const string idPrefix) { ObjectsDeleteAll(0,AN_pref+"E_"+idPrefix); }
bool AN_Exists(const string id) { return(ObjectFind(0,AN_pref+"E_"+id)>=0); }
//--- true when bar i is inside the part of history where engine objects are drawn
bool AN_CanDraw(const int i) { return(i>=AN_drawFrom && !AN_uiClean); }
//--- time of a bar that is n bars after the last bar (for extending objects to the right)
datetime AN_Future(const int n) { return((datetime)(AN_lastTime+(long)n*PeriodSeconds())); }
double   AN_Atr(const int i) { return((i>=0 && i<ArraySize(AN_atr))?AN_atr[i]:0.0); }
//--- engine row in the dashboard (slot 0..3). Call from Engine_Bar or Engine_Draw.
void AN_PanelRow(const int slot,const string label,const string value,const color c=clrNONE)
  {
   if(slot<0 || slot>3) return;
   AN_exL[slot]=label; AN_exV[slot]=value; AN_exC[slot]=c;
  }
//--- engine meter row in the dashboard (slot 0..7): a label, a bar and a value.
//    frac is 0..1, or -1..+1 with centred=true (the bar then grows left or right from the middle).
//    Pass label "" to remove the row.
void AN_PanelBar(const int slot,const string label,const double frac,const string value,const color c=clrNONE,const bool centred=false)
  {
   if(slot<0 || slot>7) return;
   AN_mL[slot]=label; AN_mV[slot]=value; AN_mF[slot]=frac; AN_mC[slot]=c; AN_mS[slot]=centred;
  }
//--- time left in the forming bar, as text
string AN_TimeLeft()
  {
   long left=(long)AN_lastTime+(long)PeriodSeconds()-(long)TimeTradeServer();
   if(AN_lastTime<=0) return("-");
   if(left<0) return("no ticks");   // the bar is due but the market is quiet or closed
   if(left>=86400) return(StringFormat("%dd %02d:%02d",(int)(left/86400),(int)((left%86400)/3600),(int)((left%3600)/60)));
   if(left>=3600) return(StringFormat("%d:%02d:%02d",(int)(left/3600),(int)((left%3600)/60),(int)(left%60)));
   return(StringFormat("%02d:%02d",(int)(left/60),(int)(left%60)));
  }
string AN_P(const double price) { return(DoubleToString(price,_Digits)); }

//+------------------------------------------------------------------+
//| Init / deinit                                                     |
//+------------------------------------------------------------------+
int OnInit()
  {
   AN_pref="AN"+AN_CODE+"_";
   AN_Palette();
   SetIndexBuffer(0,AN_bBuy,INDICATOR_DATA);
   SetIndexBuffer(1,AN_bSell,INDICATOR_DATA);
   SetIndexBuffer(2,AN_bStop,INDICATOR_DATA);
   SetIndexBuffer(3,AN_bTp1,INDICATOR_DATA);
   SetIndexBuffer(4,AN_bScore,INDICATOR_DATA);
   ArraySetAsSeries(AN_bBuy,false); ArraySetAsSeries(AN_bSell,false); ArraySetAsSeries(AN_bStop,false);
   ArraySetAsSeries(AN_bTp1,false); ArraySetAsSeries(AN_bScore,false);
   PlotIndexSetInteger(0,PLOT_DRAW_TYPE,DRAW_ARROW);
   PlotIndexSetInteger(0,PLOT_ARROW,233);
   PlotIndexSetInteger(0,PLOT_LINE_COLOR,AN_cBull);
   PlotIndexSetInteger(0,PLOT_LINE_WIDTH,2);
   PlotIndexSetString(0,PLOT_LABEL,"Buy signal");
   PlotIndexSetInteger(1,PLOT_DRAW_TYPE,DRAW_ARROW);
   PlotIndexSetInteger(1,PLOT_ARROW,234);
   PlotIndexSetInteger(1,PLOT_LINE_COLOR,AN_cBear);
   PlotIndexSetInteger(1,PLOT_LINE_WIDTH,2);
   PlotIndexSetString(1,PLOT_LABEL,"Sell signal");
   PlotIndexSetInteger(2,PLOT_DRAW_TYPE,DRAW_NONE); PlotIndexSetString(2,PLOT_LABEL,"Plan stop");
   PlotIndexSetInteger(3,PLOT_DRAW_TYPE,DRAW_NONE); PlotIndexSetString(3,PLOT_LABEL,"Plan target 1");
   PlotIndexSetInteger(4,PLOT_DRAW_TYPE,DRAW_NONE); PlotIndexSetString(4,PLOT_LABEL,"Signal score");
   for(int b=0;b<5;b++) PlotIndexSetDouble(b,PLOT_EMPTY_VALUE,EMPTY_VALUE);
   IndicatorSetString(INDICATOR_SHORTNAME,"AlgoNexta "+AN_NAME);
   IndicatorSetInteger(INDICATOR_DIGITS,_Digits);

   AN_htfOff=(PeriodSeconds(InpHTF)>PeriodSeconds(_Period))?1:0;
   AN_hHtf=iMA(_Symbol,InpHTF,MathMax(2,InpHTFLen),0,MODE_EMA,PRICE_CLOSE);
   for(int k=0;k<4;k++)
     {
      AN_hFast[k]=iMA(_Symbol,AN_mtf[k],20,0,MODE_EMA,PRICE_CLOSE);
      AN_hSlow[k]=iMA(_Symbol,AN_mtf[k],50,0,MODE_EMA,PRICE_CLOSE);
      AN_mtfDir[k]=0;
     }
   for(int s=0;s<4;s++) { AN_exL[s]=""; AN_exV[s]=""; AN_exC[s]=clrNONE; }
   for(int s=0;s<8;s++) { AN_mL[s]=""; AN_mV[s]=""; AN_mF[s]=0; AN_mC[s]=clrNONE; AN_mS[s]=false; }
   EventSetTimer(1);
   AN_uiPanel=InpShowPanel;
   AN_done=-1; AN_fresh=true; AN_tries=0; AN_dirty=true;
   Engine_Init();
   return(INIT_SUCCEEDED);
  }

//--- once a second: only the bar countdown text changes
void OnTimer()
  {
   if(AN_done<0 || !AN_uiPanel || AN_uiClean) return;
   string n=AN_pref+"D_tmv";
   if(ObjectFind(0,n)<0) return;
   ObjectSetString(0,n,OBJPROP_TEXT,AN_TimeLeft());
   ChartRedraw(0);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   ObjectsDeleteAll(0,AN_pref);
   if(AN_hHtf!=INVALID_HANDLE) IndicatorRelease(AN_hHtf);
   for(int k=0;k<4;k++)
     {
      if(AN_hFast[k]!=INVALID_HANDLE) IndicatorRelease(AN_hFast[k]);
      if(AN_hSlow[k]!=INVALID_HANDLE) IndicatorRelease(AN_hSlow[k]);
     }
   ChartRedraw(0);
  }

//+------------------------------------------------------------------+
//| Higher-timeframe trend at the close of a chart bar (no look-ahead)|
//+------------------------------------------------------------------+
int AN_HtfAt(const datetime t)
  {
   if(AN_hHtf==INVALID_HANDLE) return(0);
   int sh=iBarShift(_Symbol,InpHTF,t,false);
   if(sh<0) return(0);
   sh+=AN_htfOff;
   double e[2];
   if(CopyBuffer(AN_hHtf,0,sh,2,e)!=2) return(0);
   double c[1];
   if(CopyClose(_Symbol,InpHTF,sh,1,c)!=1) return(0);
   // e[1] is the newer value (CopyBuffer returns oldest first)
   if(c[0]>e[1] && e[1]>e[0]) return(1);
   if(c[0]<e[1] && e[1]<e[0]) return(-1);
   return(0);
  }

void AN_ReadMtf()
  {
   for(int k=0;k<4;k++)
     {
      double f[1],s[1],c[1];
      AN_mtfDir[k]=0;
      if(AN_hFast[k]==INVALID_HANDLE || AN_hSlow[k]==INVALID_HANDLE) continue;
      if(CopyBuffer(AN_hFast[k],0,1,1,f)!=1) continue;
      if(CopyBuffer(AN_hSlow[k],0,1,1,s)!=1) continue;
      if(CopyClose(_Symbol,AN_mtf[k],1,1,c)!=1) continue;
      if(f[0]>s[0] && c[0]>f[0]) AN_mtfDir[k]=1;
      else if(f[0]<s[0] && c[0]<f[0]) AN_mtfDir[k]=-1;
     }
  }

//+------------------------------------------------------------------+
//| Plan bookkeeping                                                  |
//+------------------------------------------------------------------+
int AN_Active() { return((AN_nPlans>0 && AN_plans[AN_nPlans-1].open)?AN_nPlans-1:-1); }

void AN_Close(const int k,const int why,const double price,const datetime t,const int bar)
  {
   double rem=(3.0-AN_plans[k].hits)/3.0;
   if(rem>0 && AN_plans[k].risk>0)
      AN_plans[k].rReal+=rem*(price-AN_plans[k].entry)*AN_plans[k].dir/AN_plans[k].risk;
   AN_plans[k].r=AN_plans[k].rReal;
   AN_plans[k].open=false;
   AN_plans[k].why=why;
   AN_plans[k].pEnd=price;
   AN_plans[k].t1=t;
   AN_lastEnd=bar;
   int day=(int)(t/86400);
   if(day!=AN_guardDay) { AN_guardDay=day; AN_guardR=0; }
   AN_guardR+=AN_plans[k].r;
   AN_dirty=true;
  }

//--- follow the open plan through closed bar i
void AN_Track(const int i,const datetime t,const double h,const double l,const double c)
  {
   int k=AN_Active();
   if(k<0) return;
   if(i<=AN_plans[k].bar0) return;
   int d=AN_plans[k].dir;
   AN_plans[k].bars++;
   bool stop=(d>0)?(l<=AN_plans[k].sl):(h>=AN_plans[k].sl);
   if(stop)
     {
      // conservative rule: when a bar touches both the stop and a target, the stop counts first
      AN_Close(k,(AN_plans[k].hits==0)?1:2,AN_plans[k].sl,t,i);
      return;
     }
   while(AN_plans[k].hits<3)
     {
      double tp=AN_plans[k].tp[AN_plans[k].hits];
      bool hit=(d>0)?(h>=tp):(l<=tp);
      if(!hit) break;
      AN_plans[k].rReal+=(1.0/3.0)*MathAbs(tp-AN_plans[k].entry)/AN_plans[k].risk;
      AN_plans[k].tHit[AN_plans[k].hits]=t;
      AN_plans[k].hits++;
      if(AN_BeOn())
        {
         if(AN_plans[k].hits==1) AN_plans[k].sl=AN_plans[k].entry;
         if(AN_plans[k].hits==2) AN_plans[k].sl=AN_plans[k].tp[0];
        }
      AN_dirty=true;
     }
   if(AN_plans[k].hits>=3) { AN_Close(k,3,AN_plans[k].tp[2],t,i); return; }
   if(AN_plans[k].bars>=InpMaxBars) { AN_Close(k,4,c,t,i); return; }
   double rem=(3.0-AN_plans[k].hits)/3.0;
   AN_plans[k].r=AN_plans[k].rReal+rem*(c-AN_plans[k].entry)*d/AN_plans[k].risk;
  }

void AN_Reject(const int dir,const string why)
  {
   if(AN_nRej>=AN_MAX_REJ)
     {
      for(int k=1;k<AN_nRej;k++) AN_rej[k-1]=AN_rej[k];
      AN_nRej=AN_MAX_REJ-1;
     }
   if(ArraySize(AN_rej)<AN_MAX_REJ) ArrayResize(AN_rej,AN_MAX_REJ);
   AN_rej[AN_nRej].t=AN_t;
   AN_rej[AN_nRej].p=(dir>0)?AN_l:AN_h;
   AN_rej[AN_nRej].dir=dir;
   AN_rej[AN_nRej].why=why;
   AN_nRej++;
   AN_dirty=true;
  }

string AN_GradeOf(const int score) { return(score>=80?"A":(score>=65?"B":(score>=50?"C":"D"))); }

//+------------------------------------------------------------------+
//| The engine calls this on the current closed bar.                  |
//| dir: +1 buy, -1 sell. structStop: protective structure price      |
//| (0 = none). engScore: 0..40 quality of the setup itself.          |
//| Returns true when the signal passed validation and became a plan. |
//+------------------------------------------------------------------+
bool AN_Signal(const int dir,const double structStop,const int engScore,const string tag)
  {
   if(dir==0) return(false);
   double atr=AN_atr[AN_i];
   if(atr<=0) return(false);
   int k=AN_Active();
   if(k>=0 && AN_plans[k].dir==dir) return(false);   // already in a plan this way
   AN_raw++;
   if(k>=0)
     {
      if(!InpFlip) { AN_Reject(dir,"A plan is already open"); return(false); }
     }
   else if(AN_i-AN_lastEnd<InpCooldown) { AN_Reject(dir,"Cooldown after the last plan"); return(false); }
   //--- daily loss guard
   int day=(int)(AN_t/86400);
   if(day!=AN_guardDay) { AN_guardDay=day; AN_guardR=0; }
   if(InpDayLossPct>0 && AN_guardR*InpRiskPct<=-InpDayLossPct)
     { AN_guardHits++; AN_Reject(dir,"Daily loss guard: stand down for today"); return(false); }
   //--- stop
   double entry=AN_c;
   double sl=entry-dir*InpAtrStop*atr;
   if(InpStopMode==AN_STOP_STRUCT && structStop>0 && (entry-structStop)*dir>0)
      sl=structStop-dir*InpAtrBuf*atr;
   double risk=MathAbs(entry-sl);
   if(risk<0.35*atr) { sl=entry-dir*0.35*atr; risk=0.35*atr; }
   if(risk>InpMaxStopAtr*atr) { AN_Reject(dir,"Stop wider than "+DoubleToString(InpMaxStopAtr,1)+" ATR"); return(false); }
   //--- gates and score
   string g="";
   int score=(int)MathMax(0,MathMin(40,engScore));
   int htf=AN_htf[AN_i];
   if(htf==dir) { score+=20; g+="Trend "+EnumToString(InpHTF)+" with  |  "; }
   else if(htf==0)
     {
      if(AN_Rule(1,InpStrict)) { AN_Reject(dir,"Higher timeframe is flat"); return(false); }
      score+=8; g+="Trend flat  |  ";
     }
   else
     {
      if(InpUseHTF) { AN_Reject(dir,"Against the "+StringSubstr(EnumToString(InpHTF),7)+" trend"); return(false); }
      g+="Trend against  |  ";
     }
   double vr=(AN_atrAvg[AN_i]>0)?atr/AN_atrAvg[AN_i]:1.0;
   bool volOk=(vr>=InpVolMin && vr<=InpVolMax);
   if(volOk) score+=10;
   else if(InpUseVol) { AN_Reject(dir,"Volatility ratio "+DoubleToString(vr,2)+" outside the allowed band"); return(false); }
   g+="Vol x"+DoubleToString(vr,2)+"  |  ";
   MqlDateTime dt; TimeToStruct(AN_t,dt);
   bool sess=(InpSessStart<=InpSessEnd)?(dt.hour>=InpSessStart && dt.hour<InpSessEnd):(dt.hour>=InpSessStart || dt.hour<InpSessEnd);
   if(sess) score+=10;
   else if(InpUseSession) { AN_Reject(dir,"Outside the session"); return(false); }
   //--- room to target 1: no recent opposing extreme in the way
   double room=(dir>0)?(AN_roomHi-entry):(entry-AN_roomLo);
   bool roomOk=(room<=0 || room>=AN_TpR(0)*risk);
   if(roomOk) score+=10;
   else if(AN_Rule(2,InpNeedRoom)) { AN_Reject(dir,"A level stands before target 1"); return(false); }
   g+=roomOk?"Room ok  |  ":"Level before target 1  |  ";
   //--- signal candle closes in its outer third
   double rng=AN_h-AN_l;
   double pos=(rng>0)?(AN_c-AN_l)/rng:0.5;
   bool candle=(dir>0)?(pos>=0.62):(pos<=0.38);
   if(candle) score+=10;
   else if(AN_Rule(4,InpNeedClose)) { AN_Reject(dir,"Weak signal candle"); return(false); }
   g+=candle?"Strong close":"Weak close";
   if(score>100) score=100;
   if(score<AN_LabInt("AN_LAB_GRADE",(int)InpMinGrade)) { AN_Reject(dir,"Score "+IntegerToString(score)+" below the minimum grade"); return(false); }
   //--- flip the open plan
   if(k>=0) AN_Close(k,5,AN_c,AN_t,AN_i);
   //--- create
   if(ArraySize(AN_plans)<=AN_nPlans) ArrayResize(AN_plans,AN_nPlans+64);
   int n=AN_nPlans;
   AN_plans[n].t0=AN_t; AN_plans[n].t1=AN_t; AN_plans[n].bar0=AN_i; AN_plans[n].dir=dir;
   AN_plans[n].entry=entry; AN_plans[n].sl0=sl; AN_plans[n].sl=sl; AN_plans[n].risk=risk;
   AN_plans[n].tp[0]=entry+dir*AN_TpR(0)*risk; AN_plans[n].tp[1]=entry+dir*AN_TpR(1)*risk; AN_plans[n].tp[2]=entry+dir*AN_TpR(2)*risk;
   AN_plans[n].tHit[0]=0; AN_plans[n].tHit[1]=0; AN_plans[n].tHit[2]=0;
   AN_plans[n].score=score; AN_plans[n].hits=0; AN_plans[n].open=true; AN_plans[n].why=0;
   AN_plans[n].rReal=0; AN_plans[n].r=0; AN_plans[n].pEnd=entry; AN_plans[n].bars=0;
   AN_plans[n].tag=tag; AN_plans[n].gates=g;
   AN_nPlans++; AN_passed++;
   if(dir>0) AN_bBuy[AN_i]=AN_l-0.45*atr; else AN_bSell[AN_i]=AN_h+0.45*atr;
   AN_bStop[AN_i]=sl; AN_bTp1[AN_i]=AN_plans[n].tp[0]; AN_bScore[AN_i]=score;
   AN_dirty=true;
   return(true);
  }

//+------------------------------------------------------------------+
//| Statistics over the closed plans                                  |
//+------------------------------------------------------------------+
void AN_Stats()
  {
   AN_sN=0; AN_sWin=0; AN_sTp1=0; AN_sStreak=0; AN_sNet=0; AN_sAvg=0; AN_sPF=0; AN_sDD=0; AN_sBest=0;
   double gw=0,gl=0,cum=0,peak=0;
   for(int k=0;k<AN_nPlans;k++)
     {
      if(AN_plans[k].open) continue;
      double r=AN_plans[k].r;
      AN_sN++;
      if(r>0) { AN_sWin++; gw+=r; AN_sStreak=(AN_sStreak>=0)?AN_sStreak+1:1; }
      else    { gl-=r; AN_sStreak=(AN_sStreak<=0)?AN_sStreak-1:-1; }
      if(AN_plans[k].hits>=1) AN_sTp1++;
      if(r>AN_sBest) AN_sBest=r;
      cum+=r; if(cum>peak) peak=cum; if(peak-cum>AN_sDD) AN_sDD=peak-cum;
     }
   AN_sNet=cum;
   AN_sAvg=(AN_sN>0)?cum/AN_sN:0;
   AN_sPF=(gl>0)?gw/gl:(gw>0?99.0:0);
  }

//+------------------------------------------------------------------+
//| Lot size for the risk setting                                     |
//+------------------------------------------------------------------+
double AN_Lots(const double riskDist)
  {
   double bal=(InpAccount>0)?InpAccount:AccountInfoDouble(ACCOUNT_BALANCE);
   double tv=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   double ts=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   if(riskDist<=0 || tv<=0 || ts<=0 || bal<=0) return(0);
   double lots=(bal*InpRiskPct/100.0)/(riskDist/ts*tv);
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   double mn=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double mx=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   if(step>0) lots=MathFloor(lots/step)*step;
   if(lots<mn) lots=mn;
   if(lots>mx) lots=mx;
   return(lots);
  }

//+------------------------------------------------------------------+
//| Drawing: plans                                                    |
//+------------------------------------------------------------------+
string AN_WhyText(const int why)
  {
   switch(why)
     {
      case 1: return("Stopped");
      case 2: return("Protected stop");
      case 3: return("All targets");
      case 4: return("Time stop");
      case 5: return("Closed by opposite signal");
     }
   return("Open");
  }

void AN_DrawPlans()
  {
   ObjectsDeleteAll(0,AN_pref+"P");
   ObjectsDeleteAll(0,AN_pref+"X");
   if(AN_uiClean) return;
   if(AN_uiPlans)
     {
      int from=MathMax(0,AN_nPlans-MathMax(1,InpShowPlans));
      for(int k=from;k<AN_nPlans;k++)
        {
         string n=AN_pref+"P"+IntegerToString(k)+"_";
         int d=AN_plans[k].dir;
         datetime a=AN_plans[k].t0;
         datetime b=AN_plans[k].open?AN_Future(10):AN_plans[k].t1;
         if(b<=a) b=(datetime)(a+PeriodSeconds());
         double e=AN_plans[k].entry;
         string tip=StringFormat("%s %s  |  %s  |  score %d (%s)\n%s\nEntry %s  Stop %s  Risk %s\nResult %+.2fR  (%s)",
                                 AN_NAME,d>0?"BUY":"SELL",AN_plans[k].tag,AN_plans[k].score,AN_GradeOf(AN_plans[k].score),
                                 AN_plans[k].gates,AN_P(e),AN_P(AN_plans[k].sl0),AN_P(AN_plans[k].risk),AN_plans[k].r,AN_WhyText(AN_plans[k].why));
         AN_RawBox(n+"risk",a,e,b,AN_plans[k].sl0,AN_Tint(AN_cBear,0.20),true,tip);
         AN_RawBox(n+"rw1",a,e,b,AN_plans[k].tp[0],AN_Tint(AN_cBull,0.24),true,tip);
         AN_RawBox(n+"rw2",a,AN_plans[k].tp[0],b,AN_plans[k].tp[1],AN_Tint(AN_cBull,0.17),true,tip);
         AN_RawBox(n+"rw3",a,AN_plans[k].tp[1],b,AN_plans[k].tp[2],AN_Tint(AN_cBull,0.11),true,tip);
         AN_RawSeg(n+"le",a,e,b,e,AN_cText,1,STYLE_SOLID,tip);
         AN_RawSeg(n+"ls",a,AN_plans[k].sl0,b,AN_plans[k].sl0,AN_cBear,1,STYLE_SOLID,tip);
         for(int q=0;q<3;q++)
           {
            AN_RawSeg(n+"lt"+IntegerToString(q),a,AN_plans[k].tp[q],b,AN_plans[k].tp[q],AN_cBull,1,STYLE_DOT,tip);
            if(AN_plans[k].tHit[q]>0)
               AN_RawText(n+"hk"+IntegerToString(q),AN_plans[k].tHit[q],AN_plans[k].tp[q],CharToString((uchar)252),AN_cBull,11,(d>0)?ANCHOR_LOWER:ANCHOR_UPPER,"Wingdings","Target "+IntegerToString(q+1)+" reached");
           }
         if(AN_plans[k].open && AN_plans[k].sl!=AN_plans[k].sl0)
            AN_RawSeg(n+"lp",a,AN_plans[k].sl,b,AN_plans[k].sl,AN_cWarn,1,STYLE_DASH,"Protected stop");
         //--- labels on the right edge of the open plan, compact badge on finished plans
         if(AN_plans[k].open)
           {
            datetime tl=AN_Future(11);
            AN_RawText(n+"te",tl,e,"ENTRY "+AN_P(e),AN_cText,8,ANCHOR_LEFT);
            AN_RawText(n+"ts",tl,AN_plans[k].sl0,"STOP "+AN_P(AN_plans[k].sl0)+"  -1R",AN_cBear,8,ANCHOR_LEFT);
            double tr[3]; tr[0]=AN_TpR(0); tr[1]=AN_TpR(1); tr[2]=AN_TpR(2);
            for(int q=0;q<3;q++)
               AN_RawText(n+"tt"+IntegerToString(q),tl,AN_plans[k].tp[q],"TP"+IntegerToString(q+1)+" "+AN_P(AN_plans[k].tp[q])+"  +"+DoubleToString(tr[q],1)+"R",AN_cBull,8,ANCHOR_LEFT);
           }
         else
           {
            color rc=(AN_plans[k].r>0)?AN_cBull:(AN_plans[k].r<0?AN_cBear:AN_cMuted);
            if(AN_plans[k].why==1 || AN_plans[k].why==2)
               AN_RawText(n+"sx",AN_plans[k].t1,AN_plans[k].pEnd,CharToString((uchar)251),AN_plans[k].why==1?AN_cBear:AN_cWarn,11,ANCHOR_CENTER,"Wingdings",AN_WhyText(AN_plans[k].why));
            AN_RawText(n+"rr",b,(d>0)?AN_plans[k].tp[2]:AN_plans[k].tp[2],StringFormat("%+.2fR",AN_plans[k].r),rc,9,(d>0)?ANCHOR_RIGHT_LOWER:ANCHOR_RIGHT_UPPER,"Segoe UI Semibold",tip);
           }
         datetime ah=(datetime)(a+2*PeriodSeconds()); if(ah>=b) ah=a;
         AN_RawText(n+"hd",ah,(d>0)?AN_plans[k].sl0:AN_plans[k].sl0,StringFormat("%s  %s %d",d>0?"BUY":"SELL",AN_GradeOf(AN_plans[k].score),AN_plans[k].score),d>0?AN_cBull:AN_cBear,8,(d>0)?ANCHOR_LEFT_UPPER:ANCHOR_LEFT_LOWER,"Segoe UI Semibold",tip);
        }
     }
   if(InpShowReject)
     {
      for(int k=0;k<AN_nRej;k++)
        {
         double atr=AN_atr[MathMax(0,AN_done)];
         double p=AN_rej[k].p-AN_rej[k].dir*0.30*atr;
         AN_RawText(AN_pref+"X"+IntegerToString(k),AN_rej[k].t,p,CharToString((uchar)158),AN_cNeutral,9,ANCHOR_CENTER,"Wingdings",
                    (AN_rej[k].dir>0?"Buy":"Sell")+" signal not taken: "+AN_rej[k].why);
        }
     }
  }

//+------------------------------------------------------------------+
//| Drawing: dashboard                                                |
//+------------------------------------------------------------------+
int AN_px=0,AN_py=0,AN_pw=0,AN_row=0;
bool AN_right=true;   // right-corner panels are bound to the right edge, so they stay put when the window is resized
void AN_Place(const string n,const int x,const int y)
  {
   ObjectSetInteger(0,n,OBJPROP_CORNER,AN_right?CORNER_RIGHT_UPPER:CORNER_LEFT_UPPER);
   ObjectSetInteger(0,n,OBJPROP_XDISTANCE,AN_right?(AN_pw+12-x):(AN_px+x));
   ObjectSetInteger(0,n,OBJPROP_YDISTANCE,AN_py+y);
  }

void AN_Lbl(const string id,const int x,const int y,const string txt,const color c,const int size,const bool bold=false,const ENUM_ANCHOR_POINT an=ANCHOR_LEFT_UPPER)
  {
   string n=AN_pref+"D_"+id;
   if(ObjectFind(0,n)<0)
     {
      ObjectCreate(0,n,OBJ_LABEL,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
      ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
      ObjectSetInteger(0,n,OBJPROP_ZORDER,10);
      ObjectSetString(0,n,OBJPROP_TOOLTIP,"\n");
     }
   AN_Place(n,x,y);
   ObjectSetInteger(0,n,OBJPROP_ANCHOR,an);
   ObjectSetString(0,n,OBJPROP_TEXT,txt==""?" ":txt);
   ObjectSetString(0,n,OBJPROP_FONT,bold?"Segoe UI Semibold":"Segoe UI");
   ObjectSetInteger(0,n,OBJPROP_FONTSIZE,size);
   ObjectSetInteger(0,n,OBJPROP_COLOR,c);
  }
void AN_Rect(const string id,const int x,const int y,const int w,const int h,const color bg,const color border)
  {
   string n=AN_pref+"D_"+id;
   if(ObjectFind(0,n)<0)
     {
      ObjectCreate(0,n,OBJ_RECTANGLE_LABEL,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_BORDER_TYPE,BORDER_FLAT);
      ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
      ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
      ObjectSetString(0,n,OBJPROP_TOOLTIP,"\n");
     }
   AN_Place(n,x,y);
   ObjectSetInteger(0,n,OBJPROP_XSIZE,MathMax(1,w));
   ObjectSetInteger(0,n,OBJPROP_YSIZE,MathMax(1,h));
   ObjectSetInteger(0,n,OBJPROP_BGCOLOR,bg);
   ObjectSetInteger(0,n,OBJPROP_COLOR,border);
  }
//--- one meter row at AN_row: label, a horizontal bar and a value (frac 0..1, or -1..+1 centred)
void AN_Meter(const string id,const string label,const double frac,const string value,const color bc,const bool centred)
  {
   int fs=InpFontSize;
   int tw=AN_pw-20,th=4,ty=AN_row+fs+10;
   color track=AN_Blend(AN_cNeutral,AN_cPanel,0.25);
   double f=MathMax(-1.0,MathMin(1.0,frac));
   AN_Lbl(id+"l",10,AN_row,label,AN_cMuted,fs);
   AN_Lbl(id+"v",AN_pw-10,AN_row,value,bc,fs,true,ANCHOR_RIGHT_UPPER);
   AN_Rect(id+"t",10,ty,tw,th,track,track);
   if(centred)
     {
      int half=tw/2,w=(int)MathRound(MathAbs(f)*half);
      if(w>0) AN_Rect(id+"f",(f>=0)?(10+half):(10+half-w),ty,w,th,bc,bc);
      AN_Rect(id+"z",10+half,ty-2,1,th+4,AN_cText,AN_cText);
     }
   else
     {
      int w=(int)MathRound(MathMax(0.0,f)*tw);
      if(w>0) AN_Rect(id+"f",10,ty,w,th,bc,bc);
     }
   AN_row+=fs+10+th+6;
  }
void AN_Btn(const string id,const int x,const int y,const int w,const int h,const string txt,const bool on,const string tip)
  {
   string n=AN_pref+"B_"+id;
   if(ObjectFind(0,n)<0)
     {
      ObjectCreate(0,n,OBJ_BUTTON,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
      ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
      ObjectSetInteger(0,n,OBJPROP_ZORDER,20);
      ObjectSetString(0,n,OBJPROP_FONT,"Segoe UI");
     }
   AN_Place(n,x,y);
   ObjectSetInteger(0,n,OBJPROP_XSIZE,w);
   ObjectSetInteger(0,n,OBJPROP_YSIZE,h);
   ObjectSetString(0,n,OBJPROP_TEXT,txt);
   ObjectSetInteger(0,n,OBJPROP_FONTSIZE,MathMax(7,InpFontSize-2));
   ObjectSetInteger(0,n,OBJPROP_COLOR,on?AN_cText:AN_cMuted);
   ObjectSetInteger(0,n,OBJPROP_BGCOLOR,on?AN_Blend(AN_cAccent,AN_cPanel,0.35):AN_cPanel);
   ObjectSetInteger(0,n,OBJPROP_BORDER_COLOR,AN_cBorder);
   ObjectSetInteger(0,n,OBJPROP_STATE,false);
   ObjectSetString(0,n,OBJPROP_TOOLTIP,tip);
  }
//--- one "label ......... value" line
void AN_Line(const string id,const string l,const string v,const color vc)
  {
   AN_Lbl(id+"l",10,AN_row,l,AN_cMuted,InpFontSize);
   AN_Lbl(id+"v",AN_pw-10,AN_row,v,vc,InpFontSize,true,ANCHOR_RIGHT_UPPER);
   AN_row+=InpFontSize+9;
  }
void AN_Head(const string id,const string txt)
  {
   AN_row+=4;
   AN_Rect(id+"s",10,AN_row,AN_pw-20,1,AN_cBorder,AN_cBorder);
   AN_row+=5;
   AN_Lbl(id+"h",10,AN_row,txt,AN_cAccent,MathMax(7,InpFontSize-2),true);
   AN_row+=InpFontSize+7;
  }

void AN_DrawPanel()
  {
   ObjectsDeleteAll(0,AN_pref+"D_");
   int cw=(int)ChartGetInteger(0,CHART_WIDTH_IN_PIXELS);
   int ch=(int)ChartGetInteger(0,CHART_HEIGHT_IN_PIXELS);
   int fs=InpFontSize;
   AN_pw=(int)(fs*30);
   int bh=fs+11;
   //--- buttons are always visible
   int bw=(int)(fs*5.6);
   int totalW=AN_pw;
   bool right=(InpCorner==AN_TR || InpCorner==AN_BR);
   bool bottom=(InpCorner==AN_BL || InpCorner==AN_BR);
   AN_px=right?(cw-totalW-12):12;
   AN_right=right;
   int k=AN_Active();
   int last=(k>=0)?k:(AN_nPlans-1);
   int lines=0;
   bool full=(AN_uiPanel && !AN_uiClean);
   //--- measure height first
   int hh=bh+8;
   if(full)
     {
      int ex=0,mt=3; for(int s=0;s<4;s++) if(AN_exL[s]!="") ex++;
      for(int s=0;s<8;s++) if(AN_mL[s]!="") { ex++; mt++; }
      lines=2/*state, bar clock*/+1/*mtf*/+4/*gates*/+(last>=0?7:1)+6/*stats*/+ex;
      hh=(fs+16)+lines*(fs+9)+mt*11+4*(fs+16)+(ex>0?(fs+16):0)+46+bh+(fs+12);
     }
   AN_py=bottom?(ch-hh-28):22;
   if(AN_py<4) AN_py=4;
   if(!full)
     {
      AN_Btn("panel",0,0,bw,bh,"Panel",false,"Show the dashboard");
      AN_Btn("plans",bw+3,0,bw,bh,"Plans",AN_uiPlans && !AN_uiClean,"Show or hide the trade plan zones");
      AN_Btn("clean",2*(bw+3),0,bw,bh,"Clean",AN_uiClean,"Clean mode: arrows only");
      return;
     }
   AN_Rect("bg",0,0,AN_pw,hh,AN_cPanel,AN_cBorder);
   AN_Rect("top",0,0,AN_pw,fs+16,AN_Blend(AN_cAccent,AN_cPanel,0.22),AN_cBorder);
   AN_Rect("bar",0,0,3,fs+16,AN_cAccent,AN_cAccent);
   AN_Lbl("ttl",10,4,AN_NAME,AN_cText,fs+1,true);
   if(StringLen(AN_NAME)<=18) AN_Lbl("sym",AN_pw-10,6,_Symbol+" "+StringSubstr(EnumToString(_Period),7),AN_cMuted,fs-1,false,ANCHOR_RIGHT_UPPER);
   AN_row=fs+22;
   //--- state
   if(k>=0)
      AN_Line("st",AN_plans[k].dir>0?"LONG plan open":"SHORT plan open",StringFormat("%+.2fR",AN_plans[k].r),AN_plans[k].r>=0?AN_cBull:AN_cBear);
   else
      AN_Line("st","Status",(InpDayLossPct>0 && AN_guardR*InpRiskPct<=-InpDayLossPct)?"Guard: stand down":"Waiting for a setup",AN_cMuted);
   //--- bar countdown (the timer refreshes the value once a second)
   AN_Line("tm","Bar closes in",AN_TimeLeft(),AN_cText);
   //--- multi-timeframe strip
   AN_row+=2;
   AN_Lbl("mtl",10,AN_row,"Trend",AN_cMuted,fs);
   int cell=(int)(fs*4.2);
   for(int m=0;m<4;m++)
     {
      int x=AN_pw-10-(4-m)*cell;
      color mc=(AN_mtfDir[m]>0)?AN_cBull:(AN_mtfDir[m]<0?AN_cBear:AN_cNeutral);
      AN_Rect("mt"+IntegerToString(m),x,AN_row,cell-3,fs+6,AN_Blend(mc,AN_cPanel,0.30),mc);
      AN_Lbl("mx"+IntegerToString(m),x+(cell-3)/2,AN_row+1,StringSubstr(EnumToString(AN_mtf[m]),7),AN_cText,fs-2,true,ANCHOR_UPPER);
     }
   AN_row+=fs+11;
   //--- live gates
   AN_Head("g","LIVE GATES");
   string ht=StringSubstr(EnumToString(InpHTF),7);
   AN_Line("g1",ht+" trend"+(InpUseHTF?"":" (info)"),AN_gHtf>0?"Up":(AN_gHtf<0?"Down":"Flat"),AN_gHtf>0?AN_cBull:(AN_gHtf<0?AN_cBear:AN_cMuted));
   bool vOk=(AN_gVol>=InpVolMin && AN_gVol<=InpVolMax);
   AN_Line("g2","Volatility"+(InpUseVol?"":" (info)"),"x"+DoubleToString(AN_gVol,2)+(vOk?"  ok":"  out"),vOk?AN_cBull:AN_cWarn);
   AN_Line("g3","Session"+(InpUseSession?"":" (info)"),AN_gSess?"Open":"Closed",AN_gSess?AN_cBull:AN_cWarn);
   AN_Line("g4","Spread",IntegerToString((int)SymbolInfoInteger(_Symbol,SYMBOL_SPREAD))+" pts",AN_cText);
   //--- plan
   AN_Head("p",k>=0?"OPEN PLAN":"LAST PLAN");
   if(last>=0)
     {
      int d=AN_plans[last].dir;
      AN_Line("p0",(d>0?"Buy":"Sell")+"  "+AN_plans[last].tag,"",d>0?AN_cBull:AN_cBear);
      int sc=AN_plans[last].score;
      AN_Meter("pq","Quality",sc/100.0,"Grade "+AN_GradeOf(sc)+"  "+IntegerToString(sc),sc>=80?AN_cBull:(sc>=65?AN_cAccent:AN_cWarn),false);
      AN_Line("p1","Entry",AN_P(AN_plans[last].entry),AN_cText);
      AN_Line("p2","Stop",AN_P(AN_plans[last].sl0)+"  ("+DoubleToString(AN_plans[last].risk/_Point,0)+" pts)",AN_cBear);
      AN_Line("p3","Targets",AN_P(AN_plans[last].tp[0])+" / "+AN_P(AN_plans[last].tp[2]),AN_cBull);
      AN_Line("p4","Lot for "+DoubleToString(InpRiskPct,1)+"% risk",DoubleToString(AN_Lots(AN_plans[last].risk),2),AN_cText);
      AN_Line("p5","Result",StringFormat("%+.2fR  %s",AN_plans[last].r,AN_WhyText(AN_plans[last].why)),AN_plans[last].r>0?AN_cBull:(AN_plans[last].r<0?AN_cBear:AN_cMuted));
     }
   else
      AN_Line("p0","No plan yet in the loaded history","",AN_cMuted);
   //--- engine rows
   bool anyEx=false; for(int s=0;s<4;s++) if(AN_exL[s]!="") anyEx=true;
   for(int s=0;s<8;s++) if(AN_mL[s]!="") anyEx=true;
   if(anyEx)
     {
      AN_Head("e","ENGINE");
      for(int s=0;s<4;s++)
         if(AN_exL[s]!="") AN_Line("e"+IntegerToString(s),AN_exL[s],AN_exV[s],AN_exC[s]==clrNONE?AN_cText:AN_exC[s]);
      //--- meter rows: label, bar, value
      for(int s=0;s<8;s++)
         if(AN_mL[s]!="") AN_Meter("m"+IntegerToString(s),AN_mL[s],AN_mF[s],AN_mV[s],(AN_mC[s]==clrNONE)?AN_cAccent:AN_mC[s],AN_mS[s]);
     }
   //--- statistics
   AN_Head("s","HISTORY ON THIS CHART");
   AN_Line("s1","Signals raw / taken",IntegerToString(AN_raw)+" / "+IntegerToString(AN_passed),AN_cText);
   double wr=(AN_sN>0)?(double)AN_sWin/AN_sN:0,t1r=(AN_sN>0)?(double)AN_sTp1/AN_sN:0;
   AN_Meter("s2","Won",wr,DoubleToString(100.0*wr,0)+"%  n="+IntegerToString(AN_sN),wr>=0.5?AN_cBull:AN_cWarn,false);
   AN_Meter("s3","Reached T1",t1r,DoubleToString(100.0*t1r,0)+"%",t1r>=0.5?AN_cBull:AN_cWarn,false);
   AN_Line("s4","Net / average",StringFormat("%+.1fR / %+.2fR",AN_sNet,AN_sAvg),AN_sNet>=0?AN_cBull:AN_cBear);
   AN_Line("s5","Profit factor, max dip",StringFormat("%.2f,  %.1fR",AN_sPF,AN_sDD),AN_sPF>=1?AN_cBull:AN_cBear);
   AN_Line("s6","Streak, guard days",StringFormat("%+d,  %d",AN_sStreak,AN_guardHits),AN_cText);
   //--- result sparkline: the last 24 closed plans, each bar is one plan in R
   AN_row+=4;
   int nb=24,sw=(AN_pw-20)/nb,mid=AN_row+19;
   AN_Rect("sp0",10,mid,AN_pw-20,1,AN_cBorder,AN_cBorder);
   int idx[24]; int cnt=0;
   for(int q=AN_nPlans-1;q>=0 && cnt<nb;q--) if(!AN_plans[q].open) { idx[cnt]=q; cnt++; }
   for(int q=0;q<cnt;q++)
     {
      double r=AN_plans[idx[cnt-1-q]].r;
      int hgt=(int)MathMin(18,MathMax(2,MathAbs(r)*8));
      color bc=(r>0)?AN_cBull:AN_cBear;
      AN_Rect("sp"+IntegerToString(q+1),10+q*sw,(r>0)?(mid-hgt):(mid+1),sw-2,hgt,bc,bc);
     }
   AN_row+=42;
   AN_Lbl("ft",10,AN_row,"Measured on this chart. No costs. Not a forecast.",AN_cMuted,MathMax(6,fs-3));
   AN_row+=fs+6;
   AN_Btn("panel",10,AN_row,bw,bh,"Panel",true,"Collapse the dashboard");
   AN_Btn("plans",10+bw+3,AN_row,bw,bh,"Plans",AN_uiPlans,"Show or hide the trade plan zones");
   AN_Btn("clean",10+2*(bw+3),AN_row,bw,bh,"Clean",AN_uiClean,"Clean mode: arrows only");
   AN_Lbl("ver",AN_pw-10,AN_row+3,"algonexta.com",AN_cMuted,MathMax(6,fs-3),false,ANCHOR_RIGHT_UPPER);
   //--- fit the background to what was laid out
   ObjectSetInteger(0,AN_pref+"D_bg",OBJPROP_YSIZE,AN_row+bh+8);
  }

void AN_Paint()
  {
   AN_Stats();
   AN_DrawPlans();
   if(!AN_uiClean) Engine_Draw(); else ObjectsDeleteAll(0,AN_pref+"E_");
   AN_DrawPanel();
   ChartRedraw(0);
   AN_dirty=false;
   AN_lastPaint=GetTickCount();
  }

//+------------------------------------------------------------------+
//| Alerts                                                            |
//+------------------------------------------------------------------+
void AN_Notify(const string msg)
  {
   string m="AlgoNexta "+AN_NAME+" | "+_Symbol+" "+StringSubstr(EnumToString(_Period),7)+" | "+msg;
   if(InpAlertPopup) Alert(m);
   if(InpAlertPush) SendNotification(m);
   if(InpAlertMail) SendMail("AlgoNexta "+AN_NAME,m);
  }

//+------------------------------------------------------------------+
//| Main loop                                                         |
//+------------------------------------------------------------------+
int OnCalculate(const int rates_total,const int prev_calculated,const datetime &time[],const double &open[],
                const double &high[],const double &low[],const double &close[],const long &tick_volume[],
                const long &volume[],const int &spread[])
  {
   if(rates_total<AN_WARM+20) return(0);
   ArraySetAsSeries(time,false); ArraySetAsSeries(open,false); ArraySetAsSeries(high,false);
   ArraySetAsSeries(low,false); ArraySetAsSeries(close,false); ArraySetAsSeries(tick_volume,false);
   int lastClosed=rates_total-2;
   bool fresh=(prev_calculated<=0 || AN_done<0 || AN_done>lastClosed || time[AN_done]!=AN_doneTime);
   int first;
   if(fresh)
     {
      //--- wait a few calls for the higher timeframe data, then go on without it
      if(InpUseHTF && AN_tries<15 && (AN_hHtf==INVALID_HANDLE || BarsCalculated(AN_hHtf)<=0)) { AN_tries++; return(0); }
      ArrayResize(AN_atr,rates_total); ArrayResize(AN_atrAvg,rates_total); ArrayResize(AN_htf,rates_total);
      ArrayInitialize(AN_atr,0); ArrayInitialize(AN_atrAvg,0); ArrayInitialize(AN_htf,0);
      ArrayInitialize(AN_bBuy,EMPTY_VALUE); ArrayInitialize(AN_bSell,EMPTY_VALUE);
      ArrayInitialize(AN_bStop,EMPTY_VALUE); ArrayInitialize(AN_bTp1,EMPTY_VALUE); ArrayInitialize(AN_bScore,EMPTY_VALUE);
      AN_nPlans=0; AN_nRej=0; AN_raw=0; AN_passed=0; AN_lastEnd=-100000; AN_guardDay=0; AN_guardR=0; AN_guardHits=0;
      first=MathMax(AN_WARM,rates_total-1-MathMax(300,AN_LabInt("AN_LAB_HIST",InpHistory)));
      AN_fromTime=time[MathMin(first,rates_total-1)];
      int seed=MathMax(1,first-400);
      for(int i=seed;i<first;i++)
        {
         double tr=MathMax(high[i],close[i-1])-MathMin(low[i],close[i-1]);
         AN_atr[i]=(i==seed)?tr:(AN_atr[i-1]*(InpAtrLen-1)+tr)/InpAtrLen;
         AN_atrAvg[i]=(i==seed)?AN_atr[i]:AN_atrAvg[i-1]+(AN_atr[i]-AN_atrAvg[i-1])*2.0/101.0;
        }
      AN_drawFrom=MathMax(first,rates_total-1-1500);
      AN_fresh=true;
      Engine_Reset();
      ObjectsDeleteAll(0,AN_pref+"E_");
     }
   else
     {
      first=AN_done+1;
      if(ArraySize(AN_atr)<rates_total)
        { ArrayResize(AN_atr,rates_total); ArrayResize(AN_atrAvg,rates_total); ArrayResize(AN_htf,rates_total); }
      AN_fresh=false;
     }
   AN_lastTime=time[rates_total-1];
   AN_lastClose=close[rates_total-1];
   bool worked=false;
   for(int i=first;i<=lastClosed;i++)
     {
      double tr=MathMax(high[i],close[i-1])-MathMin(low[i],close[i-1]);
      AN_atr[i]=(AN_atr[i-1]>0)?(AN_atr[i-1]*(InpAtrLen-1)+tr)/InpAtrLen:tr;
      AN_atrAvg[i]=(AN_atrAvg[i-1]>0)?AN_atrAvg[i-1]+(AN_atr[i]-AN_atrAvg[i-1])*2.0/101.0:AN_atr[i];
      AN_htf[i]=AN_HtfAt(time[i]);
      AN_bBuy[i]=EMPTY_VALUE; AN_bSell[i]=EMPTY_VALUE; AN_bStop[i]=EMPTY_VALUE; AN_bTp1[i]=EMPTY_VALUE; AN_bScore[i]=EMPTY_VALUE;
      AN_i=i; AN_t=time[i]; AN_o=open[i]; AN_h=high[i]; AN_l=low[i]; AN_c=close[i];
      double rh=high[i-1],rl=low[i-1];
      for(int q=2;q<=40;q++) { if(high[i-q]>rh) rh=high[i-q]; if(low[i-q]<rl) rl=low[i-q]; }
      AN_roomHi=rh; AN_roomLo=rl;
      int hitsBefore=-1,kb=AN_Active();
      if(kb>=0) hitsBefore=AN_plans[kb].hits;
      AN_Track(i,time[i],high[i],low[i],close[i]);
      if(InpAlertHits && !fresh && kb>=0)
        {
         if(!AN_plans[kb].open) AN_Notify("Plan closed: "+AN_WhyText(AN_plans[kb].why)+StringFormat("  %+.2fR",AN_plans[kb].r));
         else if(AN_plans[kb].hits>hitsBefore) AN_Notify("Target "+IntegerToString(AN_plans[kb].hits)+" reached");
        }
      Engine_Bar(i,time,open,high,low,close,tick_volume);
      worked=true;
     }
   //--- the forming bar never carries a signal
   AN_bBuy[rates_total-1]=EMPTY_VALUE; AN_bSell[rates_total-1]=EMPTY_VALUE; AN_bStop[rates_total-1]=EMPTY_VALUE;
   AN_bTp1[rates_total-1]=EMPTY_VALUE; AN_bScore[rates_total-1]=EMPTY_VALUE;
   if(worked)
     {
      AN_done=lastClosed; AN_doneTime=time[lastClosed];
      AN_gHtf=AN_htf[lastClosed];
      AN_gVol=(AN_atrAvg[lastClosed]>0)?AN_atr[lastClosed]/AN_atrAvg[lastClosed]:1.0;
      MqlDateTime dt; TimeToStruct(time[rates_total-1],dt);
      AN_gSess=(InpSessStart<=InpSessEnd)?(dt.hour>=InpSessStart && dt.hour<InpSessEnd):(dt.hour>=InpSessStart || dt.hour<InpSessEnd);
      AN_ReadMtf();
      AN_dirty=true;
      //--- alert once for a plan born on the bar that just closed
      int k=AN_Active();
      if(!fresh && k>=0 && AN_plans[k].bar0==lastClosed && AN_alertBar!=lastClosed)
        {
         AN_alertBar=lastClosed;
         AN_Notify(StringFormat("%s %s  grade %s (%d)  entry %s  stop %s  TP1 %s  lot %.2f",AN_plans[k].dir>0?"BUY":"SELL",AN_plans[k].tag,
                                AN_GradeOf(AN_plans[k].score),AN_plans[k].score,AN_P(AN_plans[k].entry),AN_P(AN_plans[k].sl0),AN_P(AN_plans[k].tp[0]),AN_Lots(AN_plans[k].risk)));
        }
     }
   //--- live mark of the open plan on the forming bar (display only, statistics use closed bars)
   int ka=AN_Active();
   if(ka>=0 && AN_plans[ka].risk>0)
     {
      double rem=(3.0-AN_plans[ka].hits)/3.0;
      AN_plans[ka].r=AN_plans[ka].rReal+rem*(close[rates_total-1]-AN_plans[ka].entry)*AN_plans[ka].dir/AN_plans[ka].risk;
     }
   if(AN_dirty || GetTickCount()-AN_lastPaint>2000) AN_Paint();
#ifndef AN_PUBLIC
   if(worked && GlobalVariableCheck("AN_LAB_RUN")) AN_Export(AN_fromTime,time[lastClosed]);
#endif
   return(rates_total);
  }
#ifndef AN_PUBLIC
//--- test bench: one STATS line per chart in Common\Files\AN_Lab (only while the Lab EA runs)
void AN_Export(const datetime from,const datetime to)
  {
   int lg=0,sh=0;
   for(int k=0;k<AN_nPlans;k++) { if(AN_plans[k].open) continue; if(AN_plans[k].dir>0) lg++; else sh++; }
   string f="AN_Lab\\"+AN_CODE+"_"+_Symbol+"_"+EnumToString((ENUM_TIMEFRAMES)_Period)+".txt";
   int h=FileOpen(f,FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON);
   if(h==INVALID_HANDLE) return;
   FileWriteString(h,StringFormat("STATS code=%s symbol=%s tf=%s from=%s to=%s raw=%d taken=%d closed=%d long=%d short=%d win=%.1f tp1=%.1f net=%.2f avg=%.3f pf=%.2f dd=%.2f streak=%d guard=%d\r\n",
                   AN_CODE,_Symbol,EnumToString((ENUM_TIMEFRAMES)_Period),TimeToString(from,TIME_DATE),TimeToString(to,TIME_DATE),
                   AN_raw,AN_passed,AN_sN,lg,sh,AN_sN>0?100.0*AN_sWin/AN_sN:0,AN_sN>0?100.0*AN_sTp1/AN_sN:0,AN_sNet,AN_sAvg,AN_sPF,AN_sDD,AN_sStreak,AN_guardHits));
   FileClose(h);
  }
#endif

void OnChartEvent(const int id,const long &lparam,const double &dparam,const string &sparam)
  {
   if(id==CHARTEVENT_OBJECT_CLICK)
     {
      if(sparam==AN_pref+"B_panel") { AN_uiPanel=!AN_uiPanel; if(AN_uiClean) { AN_uiClean=false; AN_uiPanel=true; } ObjectsDeleteAll(0,AN_pref+"B_"); AN_Paint(); }
      else if(sparam==AN_pref+"B_plans") { AN_uiPlans=!AN_uiPlans; AN_uiClean=false; ObjectsDeleteAll(0,AN_pref+"B_"); AN_Paint(); }
      else if(sparam==AN_pref+"B_clean") { AN_uiClean=!AN_uiClean; ObjectsDeleteAll(0,AN_pref+"B_"); AN_Paint(); }
     }
   else if(id==CHARTEVENT_CHART_CHANGE)
     {
      if(AN_done>=0) { ObjectsDeleteAll(0,AN_pref+"B_"); AN_DrawPanel(); ChartRedraw(0); }
     }
  }
#endif

//--- end of the kit ---

#define M21_STAT  50    // bars used for the delta standard deviation
#define M21_BREAK 10    // a thrust must close beyond the high / low of this many bars
#define M21_VOL   20    // bars of the tick-volume average
#define M21_MAXDV 30
#define M21_MAXTH 20

//--- per-bar series (calculation buffers, oldest = 0)
double M21_delta[];   // delta of each closed bar
double M21_src[];     // 1 = measured from M1 bars, 0 = bar-shape estimate
double M21_ses[];     // cumulative delta of the server day
double M21_run[];     // the same sum without the daily reset, used to compare two swings
double M21_hi[],M21_lo[],M21_cl[],M21_vo[];   // copies of the bar data for drawing
datetime M21_tm[];                          // open times (dynamic array, one more than the last closed bar)

//--- one divergence: two swings (b1 older, b2 newer). v1 / v2 = cumulative delta at the two swings.
struct M21_Div
  {
   int               dir,b1,b2,until;
   double            p1,p2,v1,v2,share,prom;
   bool              fired;
  };
struct M21_Thr
  {
   int               bar,dir;
   double            z;
  };
M21_Div M21_dv[M21_MAXDV];
int     M21_nDv=0;
M21_Thr M21_th[M21_MAXTH];
int     M21_nTh=0;
int     M21_pendBuy=-1,M21_pendSell=-1;   // index into M21_dv of a divergence waiting for its close

bool     M21_m1ok=false;
string   M21_noM1="";
datetime M21_m1First=0;
int      M21_start=-1,M21_lastLow=-1,M21_lastHigh=-1,M21_srcNow=-1,M21_srcFrom=0;
string   M21_lastEvent="";
int      M21_lastEventBar=-1,M21_lastEventDir=0;
int      M21_blkBar=-1;

int M21_Swing()   { return((int)MathMax(2,MathMin(10,InpSwingBars))); }
int M21_ConfN()   { return((int)MathMax(1,MathMin(10,InpConfirm))); }
int M21_Gap()     { return((int)MathMax(10,MathMin(300,InpMaxGap))); }
int M21_BlocksN() { return((int)MathMax(0,MathMin(300,InpBlocks))); }
int M21_DivN()    { return((int)MathMax(0,MathMin(20,InpDivShown))); }

void Engine_Init()
  {
   SetIndexBuffer(5,M21_delta,INDICATOR_CALCULATIONS);
   SetIndexBuffer(6,M21_src,INDICATOR_CALCULATIONS);
   SetIndexBuffer(7,M21_ses,INDICATOR_CALCULATIONS);
   SetIndexBuffer(8,M21_run,INDICATOR_CALCULATIONS);
   SetIndexBuffer(9,M21_hi,INDICATOR_CALCULATIONS);
   SetIndexBuffer(10,M21_lo,INDICATOR_CALCULATIONS);
   SetIndexBuffer(11,M21_cl,INDICATOR_CALCULATIONS);
   SetIndexBuffer(12,M21_vo,INDICATOR_CALCULATIONS);
   ArraySetAsSeries(M21_delta,false); ArraySetAsSeries(M21_src,false); ArraySetAsSeries(M21_ses,false);
   ArraySetAsSeries(M21_run,false);   ArraySetAsSeries(M21_hi,false);  ArraySetAsSeries(M21_lo,false);
   ArraySetAsSeries(M21_cl,false);    ArraySetAsSeries(M21_vo,false);
   M21_m1ok=false; M21_noM1="";
   if(_Period==PERIOD_M1) { M21_noM1="chart is M1"; return; }
   M21_m1ok=true;
   //--- ask the terminal for M1 history so the newest InpM1Cover chart bars can be measured, not estimated
   if(InpM1Cover>0)
     {
      int nb=Bars(_Symbol,_Period);
      if(nb>2)
        {
         datetime need=iTime(_Symbol,_Period,(int)MathMin(nb-1,MathMin(3000,InpM1Cover)));
         datetime tmp[];
         if(need>0) CopyTime(_Symbol,PERIOD_M1,need,TimeCurrent(),tmp);
        }
     }
  }

void Engine_Reset()
  {
   ArrayInitialize(M21_delta,EMPTY_VALUE); ArrayInitialize(M21_src,0);
   ArrayInitialize(M21_ses,0); ArrayInitialize(M21_run,0);
   ArrayInitialize(M21_hi,0); ArrayInitialize(M21_lo,0); ArrayInitialize(M21_cl,0); ArrayInitialize(M21_vo,0);
   ArrayResize(M21_tm,0);
   M21_nDv=0; M21_nTh=0; M21_pendBuy=-1; M21_pendSell=-1;
   M21_start=-1; M21_lastLow=-1; M21_lastHigh=-1; M21_srcNow=-1; M21_srcFrom=0;
   M21_lastEvent=""; M21_lastEventBar=-1; M21_lastEventDir=0; M21_blkBar=-1;
   //--- first M1 bar the terminal holds: older chart bars cannot be measured from M1
   M21_m1First=M21_m1ok?(datetime)SeriesInfoInteger(_Symbol,PERIOD_M1,SERIES_FIRSTDATE):0;
  }

//--- keep a copy of bar j (and the open time of bar j+1) for drawing
void M21_Keep(const int j,const datetime &time[],const double &high[],const double &low[],const double &close[],const long &volume[])
  {
   if(ArraySize(M21_tm)<j+2) ArrayResize(M21_tm,j+2,4096);
   M21_tm[j]=time[j]; M21_tm[j+1]=time[j+1];
   M21_hi[j]=high[j]; M21_lo[j]=low[j]; M21_cl[j]=close[j]; M21_vo[j]=(double)volume[j];
  }

//--- method 2: buy share = position of the close in the bar's range (flat bar = half / half)
double M21_Estimate(const int j)
  {
   double v=M21_vo[j],rng=M21_hi[j]-M21_lo[j];
   double buy=(rng>0)?v*(M21_cl[j]-M21_lo[j])/rng:v/2.0;
   return(2.0*buy-v);     // buy minus sell
  }

//--- method 1: closed chart bar j from the M1 bars that opened inside it; false when M1 history does not cover it
bool M21_DeltaM1(const int j,const datetime &time[],double &delta)
  {
   delta=0;
   if(!M21_m1ok || M21_m1First<=0) return(false);
   datetime t0=time[j],t1=time[j+1];
   if(M21_m1First>t0 || t1<=t0) return(false);
   MqlRates r[];
   int got=CopyRates(_Symbol,PERIOD_M1,t0,(datetime)(t1-1),r);
   if(got<=0) return(false);
   int used=0;
   for(int m=0;m<got;m++)
     {
      if(r[m].time<t0 || r[m].time>=t1) continue;
      double v=(double)r[m].tick_volume,o=r[m].open,c=r[m].close;
      if(c>o) delta+=v;
      else if(c<o) delta-=v;
      else
        {
         // a flat minute is shared by where it closed in its own range
         double rng=r[m].high-r[m].low;
         if(rng>0) delta+=v*(2.0*(c-r[m].low)/rng-1.0);
        }
      used++;
     }
   return(used>0);
  }

//--- stores delta and its source for closed bar j; bars are measured in order, so M21_srcFrom is where the current source began
void M21_Measure(const int j,const datetime &time[])
  {
   double d=0;
   int s=M21_DeltaM1(j,time,d)?1:0;
   if(s==0) d=M21_Estimate(j);
   M21_delta[j]=d; M21_src[j]=s;
   if(s!=M21_srcNow) { M21_srcNow=s; M21_srcFrom=j; }
  }

double M21_Delta(const int j)
  {
   double v=M21_delta[j];
   return((v==EMPTY_VALUE)?M21_Estimate(j):v);
  }

string M21_Vol(const double v,const bool sign)
  {
   double a=MathAbs(v);
   string s=(a>=1e6)?DoubleToString(a/1e6,1)+"M":((a>=1e3)?DoubleToString(a/1e3,1)+"k":DoubleToString(a,0));
   return((v<0?"-":(sign?"+":""))+s);
  }

//--- a swing low (dir -1) or high (dir +1) at bar s, with the swing size of closed bars on each side
bool M21_IsSwing(const int s,const int dir,const double &high[],const double &low[])
  {
   int n=M21_Swing();
   for(int q=1;q<=n;q++)
     {
      if(dir<0) { if(low[s-q]<=low[s] || low[s+q]<low[s]) return(false); }
      else      { if(high[s-q]>=high[s] || high[s+q]>high[s]) return(false); }
     }
   return(true);
  }

void M21_AddDiv(const M21_Div &d)
  {
   if(M21_nDv>=M21_MAXDV)
     {
      for(int q=1;q<M21_nDv;q++) M21_dv[q-1]=M21_dv[q];
      M21_nDv=M21_MAXDV-1;
      M21_pendBuy=(M21_pendBuy>0)?M21_pendBuy-1:-1;
      M21_pendSell=(M21_pendSell>0)?M21_pendSell-1:-1;
     }
   M21_dv[M21_nDv]=d;
   M21_nDv++;
  }

//--- a new confirmed swing at bar s (known on bar i). side +1 = swing low (possible buy), -1 = swing high
void M21_OnSwing(const int s,const int i,const int side,const double atr,const double &high[],const double &low[])
  {
   int prev=(side>0)?M21_lastLow:M21_lastHigh;
   if(side>0) M21_lastLow=s; else M21_lastHigh=s;
   // both swings must be measured the same way (M1 or estimate), or the comparison means nothing
   if(prev<M21_start || prev<M21_srcFrom || s-prev>M21_Gap()) return;
   double pNew=(side>0)?low[s]:high[s];
   double pOld=(side>0)?low[prev]:high[prev];
   // price makes a lower low (higher high) while the cumulative delta makes a higher low (lower high)
   if((pOld-pNew)*side<=0) return;
   double gain=(M21_run[s]-M21_run[prev])*side;
   if(gain<=0) return;
   double gross=0,far=pNew;
   int n=M21_Swing();
   for(int q=prev+1;q<=s;q++) gross+=MathAbs(M21_Delta(q));
   for(int q=s-n;q<=s+n;q++) far=(side>0)?MathMax(far,high[q]):MathMin(far,low[q]);
   M21_Div d;
   d.dir=side; d.b1=prev; d.b2=s; d.p1=pOld; d.p2=pNew; d.until=i+M21_ConfN()-1;
   // across a day change the count of the first swing's day is continued, so the daily reset cannot fake a divergence
   d.v1=M21_ses[prev]; d.v2=M21_ses[prev]+M21_run[s]-M21_run[prev];
   d.share=(gross>0)?gain/gross:0;          // net flow against the price move, as a share of all flow
   d.prom=MathAbs(far-pNew)/atr;            // how far the swing stands out, in ATR
   d.fired=false;
   M21_AddDiv(d);
   if(side>0) M21_pendBuy=M21_nDv-1; else M21_pendSell=M21_nDv-1;
  }

//--- a waiting divergence: dead when price breaks the swing, fired when a bar closes beyond the swing bar
bool M21_Trigger(int &p,const int i,const double &high[],const double &low[],const double &close[])
  {
   if(p<0 || p>=M21_nDv) { p=-1; return(false); }
   int dir=M21_dv[p].dir;
   bool broken=(dir>0)?(low[i]<M21_dv[p].p2):(high[i]>M21_dv[p].p2);
   if(broken) { p=-1; return(false); }
   int b2=M21_dv[p].b2;
   bool fire=(dir>0)?(close[i]>high[b2]):(close[i]<low[b2]);
   if(fire) { M21_dv[p].fired=true; return(true); }
   if(i>=M21_dv[p].until) p=-1;
   return(false);
  }

void M21_Note(const int bar,const int dir,const string what) { M21_lastEvent=what; M21_lastEventBar=bar; M21_lastEventDir=dir; }

void Engine_Bar(const int i,const datetime &time[],const double &open[],const double &high[],
                const double &low[],const double &close[],const long &volume[])
  {
   if(M21_start<0)
     {
      M21_start=i;
      // the yardstick of the first bars
      for(int j=MathMax(1,i-M21_STAT-2);j<i;j++) { M21_Keep(j,time,high,low,close,volume); M21_Measure(j,time); }
     }
   M21_Keep(i,time,high,low,close,volume);
   M21_Measure(i,time);
   double d=M21_delta[i];
   MqlDateTime a,b; TimeToStruct(time[i],a); TimeToStruct(time[i-1],b);
   bool newDay=(i==M21_start || a.day!=b.day || a.mon!=b.mon || a.year!=b.year);
   M21_ses[i]=(newDay?0:M21_ses[i-1])+d;
   M21_run[i]=(i==M21_start?0:M21_run[i-1])+d;
   double atr=AN_Atr(i);
   if(atr<=0 || i<M21_start+8) return;

   //--- statistics of the bars before this one (this bar is not part of its own yardstick).
   //    The z-score is used only when all of them were measured the same way as this bar.
   double sum=0,sq=0,vol=0;
   for(int q=1;q<=M21_STAT;q++) { double x=M21_Delta(i-q); sum+=x; sq+=x*x; }
   for(int q=1;q<=M21_VOL;q++) vol+=(double)volume[i-q];
   double mean=sum/M21_STAT,sd=MathSqrt(MathMax(0,sq/M21_STAT-mean*mean));
   double z=(sd>0 && i-M21_STAT>=M21_srcFrom)?d/sd:0;
   double volRatio=(vol>0)?(double)volume[i]/(vol/M21_VOL):1.0;
   int volPts=(volRatio>=1.8)?7:((volRatio>=1.3)?5:((volRatio>=1.0)?3:0));

   //--- 1. swings that became final on this bar
   int n=M21_Swing(),s=i-n;
   if(s-n>=M21_start)
     {
      if(M21_IsSwing(s,-1,high,low)) M21_OnSwing(s,i,1,atr,high,low);
      if(M21_IsSwing(s,1,high,low))  M21_OnSwing(s,i,-1,atr,high,low);
     }

   //--- 2. divergence confirmation: a close beyond the swing bar within the allowed bars
   int hit=-1;
   bool fireBuy=M21_Trigger(M21_pendBuy,i,high,low,close);
   bool fireSell=M21_Trigger(M21_pendSell,i,high,low,close);
   if(fireBuy)  { hit=M21_pendBuy; M21_pendBuy=-1; }
   if(fireSell) { if(hit<0) hit=M21_pendSell; M21_pendSell=-1; }
   if(hit>=0)
     {
      int dir=M21_dv[hit].dir;
      // Engine score 0..40 (divergence):
      //  a) divergence size 2..12: net delta against the price move as a share of all flow between the swings
      //  b) delta z-score of the confirming bar 0..8
      //  c) tick volume of the confirming bar against its 20-bar average 0..7
      //  d) clean swing 0..7: how far the swing stands out from its neighbours (ATR)
      //  e) cumulative delta slope agrees 0..6: rising over 5 bars (3) and since the swing (3)
      double sh=M21_dv[hit].share,pr=M21_dv[hit].prom;
      int score=(sh>=0.15)?12:((sh>=0.08)?8:((sh>=0.03)?5:2));
      double zd=z*dir;
      score+=(zd>=2.0)?8:((zd>=1.0)?5:((zd>=0.5)?3:0));
      score+=volPts;
      score+=(pr>=2.5)?7:((pr>=1.5)?5:((pr>=1.0)?3:0));
      if((M21_run[i]-M21_run[i-5])*dir>0) score+=3;
      if((M21_run[i]-M21_run[M21_dv[hit].b2])*dir>0) score+=3;
      M21_Note(i,dir,dir>0?"Bull divergence":"Bear divergence");
      AN_Signal(dir,M21_dv[hit].p2,score,dir>0?"Bull delta divergence":"Bear delta divergence");
      return;
     }

   //--- 3. delta thrust: an unusually one-sided bar that closes at its edge and breaks the recent range
   if(!InpUseThrust || MathAbs(z)<MathMax(1.0,InpThrustSig)) return;
   int td=(d>0)?1:-1;
   double h=high[i],l=low[i],c=close[i],rng=h-l;
   if(rng<=0) return;
   double edge=(td>0)?(h-c)/rng:(c-l)/rng;      // 0 = closed exactly at the extreme
   if(edge>0.25) return;
   double hh=high[i-1],ll=low[i-1];
   for(int q=2;q<=M21_BREAK;q++) { hh=MathMax(hh,high[i-q]); ll=MathMin(ll,low[i-q]); }
   double margin=((td>0)?c-hh:ll-c)/atr;
   if(margin<=0) return;
   // Engine score 0..40 (thrust):
   //  a) delta z-score 6..12   b) close location in the bar 3..8   c) tick volume against average 0..7
   //  d) clean break 1..7: distance closed beyond the 10-bar extreme (ATR)
   //  e) cumulative delta agrees 0..6: slope over 5 bars (3) and the session total on the same side (3)
   double az=MathAbs(z);
   int ts=(az>=4.0)?12:((az>=3.2)?9:6);
   ts+=(edge<=0.08)?8:((edge<=0.15)?5:3);
   ts+=volPts;
   ts+=(margin>=0.6)?7:((margin>=0.3)?5:((margin>=0.1)?3:1));
   if((M21_run[i]-M21_run[i-5])*td>0) ts+=3;
   if(M21_ses[i]*td>0) ts+=3;
   if(M21_nTh>=M21_MAXTH)
     {
      for(int q=1;q<M21_nTh;q++) M21_th[q-1]=M21_th[q];
      M21_nTh=M21_MAXTH-1;
     }
   M21_th[M21_nTh].bar=i; M21_th[M21_nTh].dir=td; M21_th[M21_nTh].z=az;
   M21_nTh++;
   M21_Note(i,td,td>0?"Thrust up":"Thrust down");
   AN_Signal(td,(td>0)?l:h,ts,(td>0?"Delta thrust up z":"Delta thrust down z")+DoubleToString(az,1));
  }

void Engine_Draw()
  {
   int lc=AN_done;
   if(M21_start<0 || lc<M21_start || ArraySize(M21_tm)<lc+2) return;

   //--- delta blocks: one thin block under each bar, height and strength grow with |delta|.
   //    Each source has its own scale; estimate-only bars are drawn fainter. Redrawn when a bar closed.
   int nb=M21_BlocksN();
   if(nb==0) AN_Erase("K");
   else if(M21_blkBar!=lc || !AN_Exists("K0"))
     {
      AN_Erase("K");
      int from=MathMax(M21_start,lc-nb+1),nM=0,nE=0;
      double meanM=0,meanE=0;
      for(int j=from;j<=lc;j++)
        {
         if(M21_src[j]>0.5) { meanM+=MathAbs(M21_Delta(j)); nM++; } else { meanE+=MathAbs(M21_Delta(j)); nE++; }
        }
      if(nM>0) meanM/=nM;
      if(nE>0) meanE/=nE;
      for(int j=from;j<=lc;j++)
        {
         double atr=AN_Atr(j);
         bool m1=(M21_src[j]>0.5);
         double scale=m1?meanM:meanE;
         if(atr<=0 || scale<=0 || !AN_CanDraw(j)) continue;
         double d=M21_Delta(j),str=MathMin(1.0,MathAbs(d)/(3.0*scale));
         double top=M21_lo[j]-0.5*atr,bottom=top-(0.08+0.7*str)*atr;
         double tint=(45.0+170.0*str)*(m1?1.0:0.45)/255.0;
         AN_Box("K"+IntegerToString(j-from),(datetime)M21_tm[j],top,(datetime)M21_tm[j+1],bottom,AN_Tint(d>=0?AN_cBull:AN_cBear,tint),true,
                "Delta "+M21_Vol(d,true)+(m1?"  (M1 tick volume)":"  (bar-shape estimate)"));
        }
      M21_blkBar=lc;
     }

   //--- divergence lines: solid when the confirming close came, dotted when it did not
   AN_Erase("D");
   int d0=MathMax(0,M21_nDv-M21_DivN());
   for(int k=d0;k<M21_nDv;k++)
     {
      if(!AN_CanDraw(M21_dv[k].b1)) continue;
      bool f=M21_dv[k].fired;
      color col=(M21_dv[k].dir>0)?AN_cBull:AN_cBear;
      double atr=AN_Atr(M21_dv[k].b2);
      string id=IntegerToString(k);
      string tip=(M21_dv[k].dir>0?"Bull":"Bear")+" delta divergence: price "+(M21_dv[k].dir>0?"lower low":"higher high")+
                 ", cumulative delta "+M21_Vol(M21_dv[k].v2,true)+" against "+M21_Vol(M21_dv[k].v1,true)+
                 (f?"  (confirmed by a close)":"  (no confirming close)");
      AN_Seg("D"+id,(datetime)M21_tm[M21_dv[k].b1],M21_dv[k].p1,(datetime)M21_tm[M21_dv[k].b2],M21_dv[k].p2,f?col:AN_Tint(col,0.60),f?2:1,f?STYLE_SOLID:STYLE_DOT,tip);
      AN_Text("Dt"+id,(datetime)M21_tm[M21_dv[k].b2],(M21_dv[k].dir>0)?M21_dv[k].p2-1.4*atr:M21_dv[k].p2+0.3*atr,
              "DELTA DIV "+M21_Vol(M21_dv[k].v2,true)+" vs "+M21_Vol(M21_dv[k].v1,true),f?col:AN_cMuted,7,
              (M21_dv[k].dir>0)?ANCHOR_UPPER:ANCHOR_LOWER,tip);
     }

   //--- thrust markers
   AN_Erase("T");
   int t0=MathMax(0,M21_nTh-10);
   for(int k=t0;k<M21_nTh;k++)
     {
      int b=M21_th[k].bar;
      if(!AN_CanDraw(b)) continue;
      double atr=AN_Atr(b);
      bool up=(M21_th[k].dir>0);
      string id=IntegerToString(k);
      string tip="Delta thrust: bar delta "+DoubleToString(M21_th[k].z,1)+" standard deviations, close at the edge, range broken";
      AN_Icon("T"+id,(datetime)M21_tm[b],up?M21_hi[b]+0.3*atr:M21_lo[b]-0.25*atr,116,AN_cAccent,9,ANCHOR_CENTER,tip);
      AN_Text("Tt"+id,(datetime)M21_tm[b],up?M21_hi[b]+0.6*atr:M21_lo[b]-1.4*atr,"THRUST z"+DoubleToString(M21_th[k].z,1),AN_cAccent,7,
              up?ANCHOR_LOWER:ANCHOR_UPPER,tip);
     }

   //--- dashboard
   double bd=M21_Delta(lc),buy=0,all=0;
   for(int q=0;q<20 && lc-q>=M21_start;q++)
     {
      double v=M21_vo[lc-q];
      buy+=(M21_Delta(lc-q)+v)/2.0; all+=v;
     }
   double share=(all>0)?MathMax(0.0,MathMin(1.0,buy/all)):0.5;
   string source=!M21_m1ok?"Estimate ("+M21_noM1+")"
                 :(M21_srcNow!=1?"Estimate (no M1 history)"
                   :(M21_srcFrom<=M21_start?"M1, all "+IntegerToString(lc-M21_start+1)+" bars"
                     :"M1, last "+IntegerToString(lc-M21_srcFrom+1)+" bars"));
   AN_PanelRow(0,"Bar delta",M21_Vol(bd,true),bd>=0?AN_cBull:AN_cBear);
   AN_PanelRow(1,"Session cum. delta",M21_Vol(M21_ses[lc],true),M21_ses[lc]>=0?AN_cBull:AN_cBear);
   AN_PanelRow(2,"Delta source",source,M21_srcNow==1?AN_cText:AN_cWarn);
   if(M21_lastEventBar>=0)
      AN_PanelRow(3,"Last",M21_lastEvent+", "+IntegerToString(lc-M21_lastEventBar)+" bars",M21_lastEventDir>0?AN_cBull:AN_cBear);
   else AN_PanelRow(3,"Last","none yet",AN_cMuted);
   AN_PanelBar(0,"Buy share, last 20 bars",(share-0.5)*2.0,DoubleToString(100.0*share,0)+"%",share>=0.5?AN_cBull:AN_cBear,true);
  }
