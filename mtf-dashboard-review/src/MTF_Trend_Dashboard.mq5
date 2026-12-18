//+------------------------------------------------------------------+
//|                                            MTF_Trend_Dashboard   |
//|                                   Copyright 2026, Deian Ivanov   |
//+------------------------------------------------------------------+
#property copyright "Copyright 2026, Deian Ivanov"
#property link      "https://www.mql5.com/en/users/deianivanov"
#property version   "1.00"
#property description "Multi-Timeframe Trend Dashboard - one table with the trend on M5, M15, M30, H1, H4 and D1:"
#property description "EMA fast/slow direction, price vs slow EMA, RSI and an overall BUY/SELL/MIXED summary."
#property indicator_chart_window
#property indicator_buffers 0
#property indicator_plots   0

input int             FastEMA    = 20;                 // Fast EMA
input int             SlowEMA    = 50;                 // Slow EMA
input int             RsiPeriod  = 14;                 // RSI period
input ENUM_BASE_CORNER Corner    = CORNER_RIGHT_UPPER; // Corner
input int             XOffset    = 10;                 // X offset
input int             YOffset    = 20;                 // Y offset
input int             FontSize   = 9;                  // Font size
input color           BgColor    = C'25,25,30';        // Background
input color           TextColor  = clrWhiteSmoke;      // Text color
input color           UpColor    = clrLimeGreen;       // Bullish color
input color           DnColor    = clrTomato;          // Bearish color
input color           FlatColor  = clrGray;            // Neutral color

string PFX="MTD_";
ENUM_TIMEFRAMES g_tf[6]={PERIOD_M5,PERIOD_M15,PERIOD_M30,PERIOD_H1,PERIOD_H4,PERIOD_D1};
string g_tfn[6]={"M5","M15","M30","H1","H4","D1"};
uint g_lastUpd=0;

int OnInit()
  {
   IndicatorSetString(INDICATOR_SHORTNAME,"MTF Trend Dashboard");
   EventSetTimer(5);
   Draw();
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   ObjectsDeleteAll(0,PFX);
  }

void OnTimer() { Draw(); }

// EMA of closes on another timeframe, computed from the oldest of 'depth' bars
bool EmaTf(ENUM_TIMEFRAMES tf,int period,int shift,double &out)
  {
   int depth=period*5+50;
   if(iBars(_Symbol,tf)<depth+shift+2) depth=iBars(_Symbol,tf)-shift-2;
   if(depth<period+2) return false;
   double k=2.0/(period+1.0);
   double e=iClose(_Symbol,tf,shift+depth-1);
   if(e==0) return false;
   for(int s=shift+depth-2;s>=shift;s--) e+=k*(iClose(_Symbol,tf,s)-e);
   out=e;
   return true;
  }

bool RsiTf(ENUM_TIMEFRAMES tf,int period,double &out)
  {
   int depth=period*10+50;
   if(iBars(_Symbol,tf)<depth+2) depth=iBars(_Symbol,tf)-2;
   if(depth<period+2) return false;
   double g=0,l=0;
   for(int s=depth;s>=0;s--)
     {
      double ch=iClose(_Symbol,tf,s)-iClose(_Symbol,tf,s+1);
      double up=MathMax(ch,0),dn=MathMax(-ch,0);
      if(s==depth) { g=up; l=dn; }
      else { g=(g*(period-1)+up)/period; l=(l*(period-1)+dn)/period; }
     }
   out=(l==0)?((g==0)?50:100):100.0-100.0/(1.0+g/l);
   return true;
  }

void Cell(string id,int x,int y,string txt,color clr)
  {
   string n=PFX+id;
   if(ObjectFind(0,n)<0) ObjectCreate(0,n,OBJ_LABEL,0,0,0);
   ObjectSetInteger(0,n,OBJPROP_CORNER,Corner);
   bool lower=(Corner==CORNER_LEFT_LOWER || Corner==CORNER_RIGHT_LOWER);
   ObjectSetInteger(0,n,OBJPROP_ANCHOR,lower?ANCHOR_LEFT_LOWER:ANCHOR_LEFT_UPPER);
   ObjectSetInteger(0,n,OBJPROP_XDISTANCE,x);
   ObjectSetInteger(0,n,OBJPROP_YDISTANCE,y);
   ObjectSetString(0,n,OBJPROP_TEXT,txt);
   ObjectSetString(0,n,OBJPROP_FONT,"Consolas");
   ObjectSetInteger(0,n,OBJPROP_FONTSIZE,FontSize);
   ObjectSetInteger(0,n,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
  }

void Draw()
  {
   int rowH=FontSize*2+4;
   int colW=FontSize*7;
   int cols=5,rows=8;
   int w=colW*cols+20,h=rowH*rows+10;
   string bg=PFX+"bg";
   if(ObjectFind(0,bg)<0) ObjectCreate(0,bg,OBJ_RECTANGLE_LABEL,0,0,0);
   ObjectSetInteger(0,bg,OBJPROP_CORNER,Corner);
   bool right=(Corner==CORNER_RIGHT_UPPER || Corner==CORNER_RIGHT_LOWER);
   bool lower=(Corner==CORNER_LEFT_LOWER || Corner==CORNER_RIGHT_LOWER);
   ObjectSetInteger(0,bg,OBJPROP_XDISTANCE,right?XOffset+w:XOffset);
   ObjectSetInteger(0,bg,OBJPROP_YDISTANCE,lower?YOffset+h:YOffset);
   ObjectSetInteger(0,bg,OBJPROP_XSIZE,w);
   ObjectSetInteger(0,bg,OBJPROP_YSIZE,h);
   ObjectSetInteger(0,bg,OBJPROP_BGCOLOR,BgColor);
   ObjectSetInteger(0,bg,OBJPROP_BORDER_TYPE,BORDER_FLAT);
   ObjectSetInteger(0,bg,OBJPROP_COLOR,FlatColor);
   ObjectSetInteger(0,bg,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,bg,OBJPROP_HIDDEN,true);
   string hdr[5]={"TF","EMA","Price","RSI","Trend"};
   int y0=lower?YOffset+h-5-rowH:YOffset+5;
   int dirY=lower?-1:1;
   for(int c=0;c<cols;c++)
     {
      int x=right?XOffset+w-10-c*colW:XOffset+10+c*colW;
      Cell("h"+IntegerToString(c),x,y0,hdr[c],TextColor);
     }
   int score=0;
   for(int r=0;r<6;r++)
     {
      int y=y0+dirY*(r+1)*rowH;
      double ef=0,es=0,rsi=0;
      bool ok=EmaTf(g_tf[r],FastEMA,0,ef) && EmaTf(g_tf[r],SlowEMA,0,es) && RsiTf(g_tf[r],RsiPeriod,rsi);
      double c0=iClose(_Symbol,g_tf[r],0);
      string s1="...",s2="...",s3="...",s4="...";
      color k1=FlatColor,k2=FlatColor,k3=FlatColor,k4=FlatColor;
      if(ok && c0>0)
        {
         bool emaUp=(ef>es),pxUp=(c0>es);
         s1=emaUp?"UP":"DOWN";   k1=emaUp?UpColor:DnColor;
         s2=pxUp?"ABOVE":"BELOW"; k2=pxUp?UpColor:DnColor;
         s3=DoubleToString(rsi,0); k3=(rsi>=55)?UpColor:((rsi<=45)?DnColor:FlatColor);
         int sc=(emaUp?1:-1)+(pxUp?1:-1)+((rsi>=55)?1:((rsi<=45)?-1:0));
         if(sc>=2) { s4="BUY"; k4=UpColor; score++; }
         else if(sc<=-2) { s4="SELL"; k4=DnColor; score--; }
         else { s4="FLAT"; k4=FlatColor; }
        }
      string rid=IntegerToString(r);
      int xs[5]={0,0,0,0,0};
      for(int c=0;c<cols;c++) xs[c]=right?XOffset+w-10-c*colW:XOffset+10+c*colW;
      Cell("r"+rid+"c0",xs[0],y,g_tfn[r],TextColor);
      Cell("r"+rid+"c1",xs[1],y,s1,k1);
      Cell("r"+rid+"c2",xs[2],y,s2,k2);
      Cell("r"+rid+"c3",xs[3],y,s3,k3);
      Cell("r"+rid+"c4",xs[4],y,s4,k4);
     }
   int yS=y0+dirY*7*rowH;
   string sum=(score>=4)?"OVERALL: STRONG BUY":((score>=2)?"OVERALL: BUY":((score<=-4)?"OVERALL: STRONG SELL":((score<=-2)?"OVERALL: SELL":"OVERALL: MIXED")));
   color sk=(score>=2)?UpColor:((score<=-2)?DnColor:FlatColor);
   Cell("sum",right?XOffset+w-10:XOffset+10,yS,sum,sk);
   ChartRedraw();
  }

int OnCalculate(const int rates_total,const int prev_calculated,const datetime &time[],
                const double &open[],const double &high[],const double &low[],const double &close[],
                const long &tick_volume[],const long &volume[],const int &spread[])
  {
   uint now=GetTickCount();
   if(prev_calculated==0 || now-g_lastUpd>2000) { g_lastUpd=now; Draw(); }
   return(rates_total);
  }
