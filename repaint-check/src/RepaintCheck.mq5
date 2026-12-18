//+------------------------------------------------------------------+
//|                                                 RepaintCheck.mq5 |
//|                                      Copyright 2026, Allan Niñal |
//|                                  https://www.allanninal.dev/mql5 |
//+------------------------------------------------------------------+
//| Does an indicator repaint? Run this Expert Advisor in the        |
//| Strategy Tester with "Every tick" (or "Every tick based on real  |
//| ticks"). It never trades. It:                                    |
//|  1. reads the indicator's buffer on the bar that has JUST closed |
//|     and stores that value with the bar's open time;              |
//|  2. on every later tick reads the same closed bars again and     |
//|     compares: a value that differs from the one stored when its  |
//|     bar closed is a repaint;                                     |
//|  3. at the end prints the result and writes a CSV report (bars   |
//|     checked, bars changed, the first changes) to the common      |
//|     Files folder of the terminal.                                |
//| The indicator is loaded with its default inputs (iCustom). With  |
//| an empty path the built-in Moving Average (iMA 14) is checked,   |
//| which every terminal has: a quick first run that must show 0.    |
//+------------------------------------------------------------------+
#property copyright "Copyright 2026, Allan Niñal"
#property link      "https://www.allanninal.dev/mql5"
#property version   "1.0"
#property description "Strategy Tester check: does an indicator change a value after its bar has closed? Reads one buffer every tick and reports every change. Never trades."
//---
input string InpIndicator="";                 // Indicator path under MQL5\Indicators, e.g. Examples\ZigZag (empty = built-in MA 14)
input int    InpBuffer   =0;                  // Buffer index to check
input int    InpWindow   =300;                // Closed bars re-read on every tick
input int    InpExamples =20;                 // Changes listed in the report
//---
//+------------------------------------------------------------------+
//| Repaint check class                                              |
//+------------------------------------------------------------------+
class CRepaintCheck
  {
private:
   int               m_handle;        // indicator handle
   int               m_buffer;        // buffer index checked
   int               m_window;        // closed bars re-read on every tick
   int               m_max_examples;  // changes kept for the report
   string            m_indicator;     // indicator path
   //--- one stored value per closed bar, in time order
   datetime          m_time[];        // bar open time
   double            m_value[];       // value read when the bar had just closed
   bool              m_changed[];     // already counted as changed
   int               m_count;         // bars stored
   datetime          m_last_closed;   // open time of the newest closed bar stored
   long              m_ticks;         // ticks seen
   int               m_changed_bars;  // closed bars whose value changed
   string            m_examples[];    // "bar, value at close, value later, seen at"

   bool              SameValue(const double a,const double b) const;
   int               FindBar(const datetime t) const;
   void              StoreClosedBar(void);
   void              CompareClosedBars(void);

public:
                     CRepaintCheck(void);
                    ~CRepaintCheck(void);
   bool              Init(const string indicator,const int buffer,const int window,const int examples);
   void              Processing(void);
   void              Report(void);
  };
//+------------------------------------------------------------------+
//| Constructor                                                      |
//+------------------------------------------------------------------+
CRepaintCheck::CRepaintCheck(void) : m_handle(INVALID_HANDLE),
                                     m_buffer(0),
                                     m_window(300),
                                     m_max_examples(20),
                                     m_count(0),
                                     m_last_closed(0),
                                     m_ticks(0),
                                     m_changed_bars(0)
  {
  }
//+------------------------------------------------------------------+
//| Destructor                                                       |
//+------------------------------------------------------------------+
CRepaintCheck::~CRepaintCheck(void)
  {
   if(m_handle!=INVALID_HANDLE)
      IndicatorRelease(m_handle);
  }
//+------------------------------------------------------------------+
//| Initialization and checking for input parameters                 |
//+------------------------------------------------------------------+
bool CRepaintCheck::Init(const string indicator,const int buffer,const int window,const int examples)
  {
   if(buffer<0 || window<10 || window>5000 || examples<0)
     {
      Print("RepaintCheck: buffer >= 0, window 10-5000, examples >= 0");
      return(false);
     }
   m_indicator=indicator;
   m_buffer=buffer;
   m_window=window;
   m_max_examples=examples;
//--- create the indicator with its default inputs; no path: the built-in moving average
   if(m_indicator=="")
     {
      m_indicator="built-in Moving Average (iMA 14, close)";
      m_handle=iMA(_Symbol,_Period,14,0,MODE_SMA,PRICE_CLOSE);
     }
   else
      m_handle=iCustom(_Symbol,_Period,m_indicator);
   if(m_handle==INVALID_HANDLE)
     {
      PrintFormat("RepaintCheck: cannot load the indicator \"%s\" (error %d)",m_indicator,GetLastError());
      return(false);
     }
   ArrayResize(m_time,0,4096);
   ArrayResize(m_value,0,4096);
   ArrayResize(m_changed,0,4096);
   ArrayResize(m_examples,0,64);
   return(true);
  }
//+------------------------------------------------------------------+
//| Two buffer values are the same when both are equal or differ     |
//| only by rounding noise; EMPTY_VALUE is a value of its own        |
//+------------------------------------------------------------------+
bool CRepaintCheck::SameValue(const double a,const double b) const
  {
   if(a==b)
      return(true);
   if(a==EMPTY_VALUE || b==EMPTY_VALUE)
      return(false);
   return(MathAbs(a-b)<=1e-10*MathMax(1.0,MathMax(MathAbs(a),MathAbs(b))));
  }
//+------------------------------------------------------------------+
//| Index of the stored bar with open time t, -1 if not stored       |
//| (binary search: m_time is sorted)                                |
//+------------------------------------------------------------------+
int CRepaintCheck::FindBar(const datetime t) const
  {
   int lo=0,hi=m_count-1;
   while(lo<=hi)
     {
      int mid=(lo+hi)/2;
      if(m_time[mid]==t)
         return(mid);
      if(m_time[mid]<t)
         lo=mid+1;
      else
         hi=mid-1;
     }
   return(-1);
  }
//+------------------------------------------------------------------+
//| Step 1: store the value of the bar that has just closed          |
//+------------------------------------------------------------------+
void CRepaintCheck::StoreClosedBar(void)
  {
   datetime t1=iTime(_Symbol,_Period,1);
   if(t1==0 || t1==m_last_closed)
      return;
//--- read it; CopyBuffer fails while the indicator is still calculating, and asking for the data is
//--- also what makes the tester calculate an indicator created with iCustom (BarsCalculated stays
//--- below Bars until the first request, so it cannot be used as a "ready" test before reading)
   double v[1];
   if(CopyBuffer(m_handle,m_buffer,1,1,v)!=1)
      return;
//--- append it: bars close in time order, so the arrays stay sorted
   int n=m_count;
   ArrayResize(m_time,n+1,4096);
   ArrayResize(m_value,n+1,4096);
   ArrayResize(m_changed,n+1,4096);
   m_time[n]=t1;
   m_value[n]=v[0];
   m_changed[n]=false;
   m_count++;
   m_last_closed=t1;
  }
//+------------------------------------------------------------------+
//| Step 2: read the last closed bars again and compare              |
//+------------------------------------------------------------------+
void CRepaintCheck::CompareClosedBars(void)
  {
   if(m_count==0)
      return;
   double   v[];
   datetime t[];
   int n=MathMin(m_window,m_count);
   if(CopyBuffer(m_handle,m_buffer,1,n,v)!=n || CopyTime(_Symbol,_Period,1,n,t)!=n)
      return;
   for(int k=0; k<n; k++)
     {
      int i=FindBar(t[k]);
      if(i<0 || m_changed[i] || SameValue(m_value[i],v[k]))
         continue;
      //--- a closed bar's value differs from the one read when it closed: a repaint
      m_changed[i]=true;
      m_changed_bars++;
      int m=ArraySize(m_examples);
      if(m<m_max_examples)
        {
         ArrayResize(m_examples,m+1);
         m_examples[m]=StringFormat("%s,%s,%s,%s",TimeToString(m_time[i]),
                                    m_value[i]==EMPTY_VALUE ? "empty" : DoubleToString(m_value[i],_Digits),
                                    v[k]==EMPTY_VALUE ? "empty" : DoubleToString(v[k],_Digits),
                                    TimeToString(TimeCurrent(),TIME_DATE|TIME_SECONDS));
        }
     }
  }
//+------------------------------------------------------------------+
//| One tick: store a newly closed bar, then compare                 |
//+------------------------------------------------------------------+
void CRepaintCheck::Processing(void)
  {
   m_ticks++;
   StoreClosedBar();
   CompareClosedBars();
  }
//+------------------------------------------------------------------+
//| Step 3: the report (Journal line and CSV in Common\Files)        |
//+------------------------------------------------------------------+
void CRepaintCheck::Report(void)
  {
   string verdict=(m_count==0 ? "no closed bar was checked" :
                   (m_changed_bars==0 ? "no value changed after its bar closed" : "the indicator REPAINTS"));
   PrintFormat("RepaintCheck %s %s, buffer %d: %I64d ticks, %d closed bars checked, %d changed after the close: %s",
               m_indicator,EnumToString(_Period),m_buffer,m_ticks,m_count,m_changed_bars,verdict);
   string name=StringFormat("repaint_check_%s_%s.csv",_Symbol,StringSubstr(EnumToString(_Period),7));
   int fh=FileOpen(name,FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_COMMON);
   if(fh==INVALID_HANDLE)
      return;
   FileWriteString(fh,StringFormat("indicator,%s\nbuffer,%d\nticks,%I64d\nbars_checked,%d\nchanged_after_close,%d\nverdict,%s\n",
                                   m_indicator,m_buffer,m_ticks,m_count,m_changed_bars,verdict));
   FileWriteString(fh,"bar,value_at_close,value_later,seen_at\n");
   for(int k=0; k<ArraySize(m_examples); k++)
      FileWriteString(fh,m_examples[k]+"\n");
   FileClose(fh);
  }
//---
CRepaintCheck ExtCheck;
//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit(void)
  {
   if(!ExtCheck.Init(InpIndicator,InpBuffer,InpWindow,InpExamples))
      return(INIT_FAILED);
   return(INIT_SUCCEEDED);
  }
//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick(void)
  {
   ExtCheck.Processing();
  }
//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   ExtCheck.Report();
  }
//+------------------------------------------------------------------+
