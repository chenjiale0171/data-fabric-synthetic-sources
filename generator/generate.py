"""Rebuild six bounded snapshots. All identities, measurements and events are fictional."""
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
from random import Random
from math import sin,cos,pi
from collections import Counter
import json,sys

ROOT=Path(__file__).resolve().parents[1]
today=date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else datetime.now(timezone(timedelta(hours=8))).date()
days=180
names=dict(public_health='区域公共卫生',environment='生态环境监测',transportation='城市交通运行',industry='工业设备运维',energy='能源与电力',economy='城市社会经济')
db={n:{} for n in names}
tables={}
stats=Counter()
definitions=dict(city_id='虚拟城市编号',district_id='行政区编号',enterprise_id='企业统一编号',stat_date='业务统计日期（北京时间）',observed_at='采集时间（北京时间）',longitude='经度',latitude='纬度',person_id='合成居民编号',facility_id='医疗机构编号',visit_id='门急诊编号',station_id='环境站编号',road_id='道路编号',sensor_id='传感器编号',device_id='设备编号',fault_id='故障编号',plant_id='电站编号',substation_id='变电站编号',meter_id='电表编号',route_id='公交线路编号',workshop_id='车间编号',traffic_id='交通监测站编号')
def table(key,label,spec,refs=''):
    cols=[]
    for item in spec.split():
        k,desc,typ,unit=(item+':::').split(':')[:4]
        cols.append(dict(name=k,definition=desc or definitions.get(k,label+'唯一编号'),type={'':'TEXT','i':'INTEGER','r':'REAL'}[typ],unit=unit,key=not cols))
    links=[{'from':tables[t]['columns'][0]['name'],'table':t,'to':tables[t]['columns'][0]['name']} for t in refs.split()]
    tables[key]=db[group][key]=dict(label=label,columns=cols,foreign_keys=links,rows=[])

geo='city_id district_id longitude::r:度 latitude::r:度'
time='district_id stat_date observed_at'
group='public_health'
table('residents','居民健康档案','person_id city_id district_id birth_year:出生年份:i sex:性别 chronic:慢病类型')
table('facilities','医疗机构','facility_id '+geo+' facility_name:机构名称 beds:床位数:i:张')
table('visits','门急诊记录','visit_id person_id facility_id '+time+' department:就诊科室 fee:就诊费用:r:元','residents facilities')
table('diagnoses','疾病诊断记录','diagnosis_id visit_id code:模拟诊断代码 disease:诊断名称','visits')
table('lab_tests','实验室检验','test_id visit_id item:检验项目 result:原始检验结果:r unit:结果单位','visits')
table('followups','慢性病随访','followup_id person_id facility_id stat_date systolic:收缩压:i:mmHg adherence:用药依从性','residents facilities')
table('vaccines','疫苗接种','dose_id person_id facility_id stat_date vaccine:疫苗名称 dose:剂次:i','residents facilities')
table('surveillance','传染病监测','report_id facility_id district_id stat_date disease:监测病种 cases:模拟报告病例数:i:例','facilities')
table('health_daily','区域健康统计','summary_id city_id district_id stat_date visits:原始门急诊量（去重前业务基数）:i respiratory:呼吸科就诊人次:i')
group='environment'
table('stations','环境监测站点','station_id '+geo+' station_name:站点名称')
def obs(key,title,cols):
    table(key,title,'record_id station_id '+time+' '+cols,'stations')
obs('air','空气质量监测','pm25:细颗粒物原始浓度:r unit:颗粒物单位 no2:二氧化氮浓度:r:μg/m³')
obs('weather','气象观测','temp_c:日均气温:r:℃ humidity:相对湿度:r:% rain_mm:日降水量:r:mm wind_ms:风速:r:m/s')
obs('water','地表水质监测','ph:酸碱度:r oxygen:溶解氧:r:mg/L')
obs('soil','土壤质量监测','moisture:含水率:r:% lead:铅含量:r:mg/kg')
table('emissions','企业污染排放','emission_id enterprise_id district_id stat_date co2:二氧化碳排放量:r:吨 so2:二氧化硫排放量:r:kg')
obs('noise','噪声监测','decibel:等效声级:r:dB')
obs('warnings','环境预警事件','kind:预警类别 severity:预警级别')
group='transportation'
table('roads','道路基础信息','road_id '+geo+' road_name:道路名称 length:道路长度:r:km')
table('traffic_stations','交通监测站点','traffic_id road_id district_id lanes:车道数:i','roads')
table('flows','实时交通流量','flow_id traffic_id '+time+' cars:一小时车辆数:i:辆 speed:平均车速:r:km/h','traffic_stations')
table('congestion','道路拥堵指数','index_id road_id '+time+' congestion:通行时间与自由流时间比:r','roads')
table('accidents','交通事故记录','event_id road_id '+time+' severity:事故等级 delay_min:延误时长:i:分钟','roads')
table('routes','公共交通线路','route_id road_id district_id route_name:线路名称 stops:站点数:i','roads')
table('passengers','公交客流记录','trip_id route_id district_id stat_date passengers:日上车人次:i','routes')
table('construction','道路施工事件','work_id road_id district_id stat_date duration:施工天数:i:天 reason:施工内容','roads')
group='industry'
table('factories','工业企业','enterprise_id '+geo+' factory_name:工厂名称 sector:行业')
table('workshops','生产车间','workshop_id enterprise_id line:生产线名称','factories')
table('devices','设备基础档案','device_id workshop_id enterprise_id model:设备型号 installed:投运年份:i','workshops factories')
table('sensors','传感器信息','sensor_id device_id kind:测量类型 unit:标准单位','devices')
table('telemetry','设备运行监测','reading_id sensor_id device_id enterprise_id '+time+' value:原始传感器读数:r unit:原始单位 output:设备当日产量（同设备同日只计一次）:i:件','sensors devices factories')
table('alarms','设备报警记录','alarm_id device_id observed_at category:报警类别 level:报警等级:i','devices')
table('faults','故障记录','fault_id device_id '+time+' reason:故障类型 downtime:停机时长:r:小时','devices')
table('repairs','维修工单','ticket_id fault_id device_id stat_date cost:维修费用:r:元 action:处置措施','faults devices')
table('inspections','设备巡检报告','inspection_id device_id stat_date summary:巡检文字记录 score:设备状态评分:i','devices')
group='energy'
table('plants','发电站信息','plant_id '+geo+' capacity:装机容量:r:MW')
table('substations','变电站信息','substation_id plant_id district_id voltage:电压等级:i:kV','plants')
table('meters','智能电表','meter_id substation_id enterprise_id district_id category:用电类型','substations')
table('consumption','分时用电记录','usage_id meter_id enterprise_id '+time+' amount:分时电量:r unit:电量单位 slot:时段','meters')
table('load_daily','区域电力负荷','load_id substation_id '+time+' peak:日峰值负荷:r:MW mean_load:日均负荷:r:MW','substations')
table('renewables','新能源发电','generation_id plant_id district_id stat_date solar:光伏发电量:r:MWh wind:风电发电量:r:MWh','plants')
table('storage','储能设备运行','storage_id substation_id '+time+' charge:荷电状态:r:% discharge:放电电量:r:MWh','substations')
group='economy'
table('districts','行政区域','district_id city_id city_name:城市名称 district_name:区名 area:面积:r:平方公里 longitude::r:度 latitude::r:度')
table('population','人口结构','pop_id district_id stat_date population:常住人口:i:人 elderly:老年人口:i:人','districts')
table('enterprises','企业登记','enterprise_id district_id company:企业名称 sector:行业 employees:员工数:i','districts')
table('employment','就业统计','job_id district_id stat_date employed:就业人数:i:人 unemployment:失业率:r:%','districts')
table('income','居民收入','income_id district_id stat_date disposable:月人均可支配收入:r:元','districts')
table('spending','消费统计','spend_id district_id stat_date retail:日零售额:r:万元','districts')
table('indicators','区域经济指标','metric_id city_id district_id stat_date gdp:月度模拟增加值:r:万元 growth:同比增速:r:%','districts')
def add(key,*args):
    t=tables[key]
    row=dict(zip([c['name'] for c in t['columns']],args,strict=True))
    t['rows'].append(row)

for i in range(8):
    city='C'+str(i//4+1)
    d=f'D{i+1:02}'
    region=['云川','晴湾','竹原','石桥','星河','湖光','南泽','青峪'][i]
    loc=[city,d,round(115+i*.25,3),round(30+i*.18,3)]
    pop=120000+i*23000
    add('districts',d,city,['澄城','梧城'][i//4],region+'区',130+i*7,*loc[-2:])
    facility='H'+d
    station='S'+d
    road='R'+d
    route='B'+d
    plant='P'+d
    sub='U'+d
    add('facilities',facility,*loc,region+'模拟医院',150+30*i)
    add('stations',station,*loc,region+'观测站')
    add('roads',road,*loc,region+'大道',3+i*.7)
    add('traffic_stations','T'+d,road,d,4+i%3)
    add('routes',route,road,d,f'{101+i}路',12+i)
    add('plants',plant,*loc,120+i*18)
    add('substations',sub,plant,d,110)
    residents=[f'{d}A{x:03}' for x in range(160)]
    for x,p in enumerate(residents):
        add('residents',p,city,d,1945+(x*7+i)%76,'男女'[x%2],['高血压','糖尿病','无','无','无'][x%5])
    firms=[]
    for j in range(2):
        firm=f'E{d}{j}'
        firms.append(firm)
        company=region+['智造','新材'][j]+'模拟公司'
        sector=['机械制造','材料加工'][j]
        add('enterprises',firm,d,company,sector,300+30*i+40*j)
        add('factories',firm,*loc,company,sector)
        add('workshops','W'+firm,firm,'装配线' if j==0 else '加工线')
        add('meters','M'+firm,sub,firm,d,'工业')
        for h in range(2):
            dev=firm+str(h)
            add('devices',dev,'W'+firm,firm,['压缩机','电机'][h],2016+i%5)
            add('sensors',dev+'T',dev,'温度','℃')
            add('sensors',dev+'V',dev,'振动','mm/s')
    for delta in reversed(range(days)):
        day=today-timedelta(days=delta)
        datekey=day.isoformat()
        n=day.toordinal()
        k=d+day.strftime('%Y%m%d')
        rng=Random(k)
        at=datekey+' 08:00:00'
        stamp=[d,datekey,at]
        weekend=day.weekday()>=5
        temp=round(16-13*cos((n-20)*2*pi/365.2425)+rng.gauss(0,3)+i*.3,1)
        rain=round(rng.uniform(1,45),1) if rng.random()<.28 else 0
        wind=round(rng.uniform(.5,8),2)
        output=round((.67 if weekend else 1)*(700+40*i+rng.gauss(0,90)))
        cars=round((850+80*i+rng.gauss(0,120))*(.73 if weekend else 1))
        pm=round(max(5,output*.045+cars*.02-wind*3-rain*.5+rng.gauss(0,10)),1)
        add('air',k,station,*stamp,pm,'μg/m³',round(cars*.03+5,1))
        add('weather',k,station,*stamp,temp,round(min(98,55+rain+rng.uniform(-12,12)),1),rain,wind)
        add('water',k,station,*stamp,round(rng.uniform(6.7,8.3),2),round(10-.08*temp,2))
        if n%7==0:add('soil',k,station,*stamp,round(25+rain*.4,1),round(rng.uniform(10,30),1))
        add('noise',k,station,*stamp,round(42+cars*.016,1))
        if pm>55 or rain>30:add('warnings',k,station,*stamp,'颗粒物' if pm>55 else '强降水','橙色' if pm>75 else '黄色')
        construction=(n+i)%43==0
        if construction:add('construction',k,road,d,datekey,1,'路面养护')
        congestion=round(1+cars/2000+rain*.01+construction*.7,2)
        add('flows',k,'T'+d,*stamp,cars,round(65/congestion,2))
        add('congestion',k,road,*stamp,congestion)
        if rng.random()<.06+rain*.004:add('accidents',k,road,*stamp,rng.choice(['一般','轻微']),rng.randint(10,70))
        add('passengers',k,route,d,datekey,int(cars*3.5))
        resp=max(0,round(pm/24+abs(temp-19)/12+rng.gauss(0,1)))
        visits=resp+rng.randint(2,5)
        add('health_daily',k,city,d,datekey,visits,resp)
        add('surveillance',k,facility,d,datekey,'流感',rng.randint(0,resp))
        for a in range(visits):
            v=f'{k}-{a}'
            person=rng.choice(residents)
            illness=0 if a<resp else rng.choice([1,2])
            add('visits',v,person,facility,d,datekey,datekey+f' {8+a%10:02}:30:00',['呼吸科','内分泌科','心内科'][illness],round(rng.uniform(30,480),2))
            add('diagnoses',v+'D',v,['J06','E11','I10'][illness],['上呼吸道感染','2型糖尿病','高血压'][illness])
            add('lab_tests',v+'L',v,'空腹血糖',round(rng.uniform(4,6)+3*(illness==1),2),'mmol/L')
        if n%3==0:add('followups',k,residents[5*(n%32)],facility,datekey,rng.randint(110,165),rng.choice(['良好','一般']))
        if n%2==0:add('vaccines',k,residents[(n//2)%160],facility,datekey,'模拟流感疫苗',1)
        for j,firm in enumerate(firms):
            uid=k+str(j)
            add('emissions',uid,firm,d,datekey,round(output*.03,2),round(output*.004,2))
            for h in range(2):
                dev=firm+str(h)
                cycle=44+i+j*5+h
                age=(n+13*i+7*j+17*h)%cycle
                wear=(age/cycle)**4
                vibration=round(1.6+wear*6+rng.gauss(0,.45),2)
                heat=round(40+.3*temp+wear*26+rng.gauss(0,2),2)
                units=round(output*.25*(.2 if age==cycle-1 else 1))
                event=uid+str(h)
                for s,value,unit in [('T',heat,'℃'),('V',vibration,'mm/s')]:
                    add('telemetry',event+s,dev+s,dev,firm,*stamp,value,unit,units)
                if vibration>5:add('alarms',event,dev,at,'振动过高',2 if vibration>6 else 1)
                if age==cycle-1:
                    add('faults',event,dev,d,datekey,datekey+' 14:00:00','轴承磨损',round(rng.uniform(1,7),1))
                    add('repairs',event+'R',event,dev,datekey,round(rng.uniform(100,2000),2),'更换轴承')
                if n%7==0:add('inspections',event,dev,datekey,'振动偏高，建议检查轴承' if vibration>4 else '运行平稳，未见异常',int(100-wear*50))
            for z,slot in enumerate(['00','06','12','18']):
                add('consumption',uid+slot,'M'+firm,firm,d,datekey,datekey+' '+slot+':00:00',round(output*[.5,1,1.4,.8][z]+abs(temp-20)*10,1),'kWh',['谷','平','峰','平'][z])
        load=round(20+i*4+abs(temp-20)*1.4+output*.017+rng.gauss(0,2),2)
        add('load_daily',k,sub,*stamp,round(load*1.34,2),load)
        add('renewables',k,plant,d,datekey,round(95-rain,2),round(wind*8,2))
        add('storage',k,sub,*stamp,rng.randint(30,95),round(load*.1,2))
        add('spending',k,d,datekey,round(pop*.004*(1.3 if weekend else 1)+rng.gauss(0,20),2))
        if day.day==1:
            people=pop+day.month*100+(day.year-2026)*1200
            add('population',k,d,datekey,people,int(people*.18))
            add('employment',k,d,datekey,int(people*.55),round(rng.uniform(3,6),1))
            add('income',k,d,datekey,4200+200*i+day.month*10)
            add('indicators',k,city,d,datekey,round(people*.8,1),round(rng.uniform(2,7),2))

# Inject reproducible faults into selected raw measurements. Never corrupt business keys.
dirty={'visits':'fee','lab_tests':'result','air':'pm25','weather':'humidity','flows':'speed',
       'telemetry':'value','consumption':'amount','spending':'retail','load_daily':'peak'}
for key,col in dirty.items():
    t=tables[key]
    rows=[]
    pk=t['columns'][0]['name']
    for r in t['rows']:
        rng=Random(key+r[pk])
        if rng.random()<.045:
            r[col]=None
            stats['缺失']+=1
        elif rng.random()<.013:
            r[col]=-999
            stats['异常值']+=1
        elif 'unit' in r and rng.random()<.045:
            unit,factor={'℃':('℉',1.8),'mm/s':('cm/s',.1),'kWh':('MWh',.001),'μg/m³':('mg/m³',.001),'mmol/L':('mg/dL',18)}[r['unit']]
            r[col]=round(r[col]*factor+(32 if unit=='℉' else 0),6)
            r['unit']=unit
            stats['混合单位']+=1
        if 'observed_at' in r and rng.random()<.035:
            r['observed_at']=r['observed_at'].replace('-','/')
            stats['异形时间']+=1
        if key=='visits' and rng.random()<.03:
            r['department']+='门诊'
            stats['科室异名']+=1
        if key in ('flows','consumption','lab_tests','telemetry') and rng.random()<.014:
            r[{'flows':'traffic_id','consumption':'meter_id','lab_tests':'visit_id','telemetry':'sensor_id'}[key]]=None
            stats['缺关联']+=1
        rows.append(r)
        if rng.random()<.018:
            rows.append(dict(r,**{pk:r[pk]+'-DUP'}))
            stats['重复业务记录']+=1
    t['rows']=rows

# Optional weekly metadata and monthly batch fields. Core columns never change.
week=today.strftime('%G-W%V')
for key in dirty:
    t=tables[key]
    t['columns'][1]['definition']+='（字典复核周 '+week+'）'
    if today.month%2==0:
        t['columns'].append(dict(name='batch_month',type='TEXT',definition='原始记录月份（偶数月发布的可选列）'))
        for r in t['rows']:
            r['batch_month']=r.get('stat_date',r[t['columns'][0]['name']][3:9])[:7].replace('-','')

assert [len(g) for g in db.values()]==[9,8,8,9,7,7]
ids={k:{r[t['columns'][0]['name']] for r in t['rows']} for k,t in tables.items()}
dictionary=['# 字段字典','全部数据均为合成。PK 为记录主键，FK 为源内关联。']
relations=['# 表关联','先去重并按目标粒度聚合，再连接。','']
for group,entries in db.items():
    dictionary.append('## '+names[group])
    relations.append('## '+names[group])
    for key,t in entries.items():
        fields={c['name'] for c in t['columns']}
        assert t['rows'] and len(ids[key])==len(t['rows']),key
        dictionary.extend(['### '+t['label']+' · '+key,'','|字段|类型|含义|单位|','|---|---|---|---|'])
        for c in t['columns']:
            dictionary.append('|{}|{}|{}|{}|'.format(c['name']+(' (PK)' if c.get('key') else ''),c['type'],c['definition'],c.get('unit','')))
        dictionary.append('')
        for fk in t['foreign_keys']:
            assert fk['table'] in entries
            relations.append("- "+key+"."+fk['from']+" → "+fk['table']+"."+fk['to'])
        for r in t['rows']:
            assert set(r)==fields
            for fk in t['foreign_keys']:
                assert r[fk['from']] is None or r[fk['from']] in ids[fk['table']]
            if 'district_id' in r:assert r['district_id'] in ids['districts']
            if 'enterprise_id' in r:assert r['enterprise_id'] in ids['enterprises']
    doc=dict(format='data-fabric-tabular/v1',label=names[group],synthetic=True,as_of=today.isoformat(),tables=entries)
    def dump(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    # A line per record keeps changes reviewable in Git.
    payload=dump(doc).replace('},{','},\n{')+'\n'
    assert json.loads(payload)==doc
    assert len(payload.encode())<20*1024**2
    rows=sum(len(t['rows']) for t in entries.values())
    print(group,len(entries),rows,len(payload.encode()))
    (ROOT/'sources'/(group+'.json')).write_bytes(payload.encode())
for filename,lines in [('数据字典',dictionary),('表关联说明',relations)]:
    (ROOT/'docs'/(filename+'.md')).write_bytes(('\n'.join(lines)+'\n').encode())
print(today,dict(stats))

