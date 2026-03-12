
import re
from typing import Mapping,Match, Iterator, Union
from types import CodeType
import asyncio
from multiprocessing import Pool
import unreal

# class NLog:
class DateLog:
    year: int = 0
    month: int = 0
    day: int = 0
    hour: int = 0
    minute: int = 0
    second: int = 0
    millisecond: int = 0
    def __str__(self):
        #2026.02.04-15.14.27:121
        return (f"{self.year}.{str(self.month+100)[-2:]}.{str(self.day+100)[-2:]}-"+
                f"{str(self.hour+100)[-2:]}.{str(self.minute+100)[-2:]}."+
                f"{str(self.second+100)[-2:]}:{str(self.millisecond+1000)[-3:]}") 

    def __init__(self, 
            year: int = 0,
            month: int = 0,
            day: int = 0,
            hour: int = 0,
            minute: int = 0,
            second: int = 0,
            millisecond: int = 0 ):
        self.year=year
        self.month=month
        self.day=day
        self.hour=hour
        self.minute=minute
        self.second=second
        self.millisecond=millisecond

    def set_day_from_str(self,string:str):
        #example 2026.01.31
        split=string.split(".")
        match len(split):
            # case 1:
            #     self.day=int(split[0])
            # case 2:
            #     self.month=int(split[0])
            #     self.day=int(split[1])
            case 3:
                self.year=int(split[0])
                self.month=int(split[1])
                self.day=int(split[2])
            case _:
                raise ValueError(f"day split have {len(split)}, should be 3"+
                                    f"\nSplit look {split}"+
                                    "\nexample string \"2026.01.31\"")
    def set_hour_from_str(self,string:str):
        #example 15.14.27
        split=string.split(".")
        match len(split):
            # case 1:
            #     self.hour=int(split[0])
            # case 2:
            #     self.hour=int(split[0])
            #     self.minute=int(split[1])
            case 3:
                self.hour=int(split[0])
                self.minute=int(split[1])
                self.second=int(split[2])
            case _:
                raise ValueError(f"hour split have {len(split)}, should be 3."+
                                    f"\nSplit look {split}"+
                                    "\nexample string \"15.14.27\"")
        
    def create_form_str(string:str):
        self=DateLog()
        #2026.02.04-15.14.27:121
        split_day_hour = string.split("-")
        if(len(split_day_hour)!=2):
            raise ValueError("separation of day from hour fail, "+
                                f"split have {len(split_day_hour)}"+
                                f"split look {split_day_hour}")
        self.set_day_from_str(split_day_hour[0])
        split_hour_millisecond=split_day_hour[1].split(":")
        if(len(split_hour_millisecond)!=2):
            raise ValueError("separation of day from hour fail, "+
                                f"split have {len(split_hour_millisecond)}"+
                                f"split look {split_hour_millisecond}")
        self.millisecond=int(split_hour_millisecond[1])
        self.set_hour_from_str(split_hour_millisecond[0])
        return self
        
class Log:
    data=None
    id:int=-1
    order:int
    category:list[str]
    message:str=None
    file_start_bit:int
    file_end_bit:int
    
    def __init__(self,file_start_bit:int, file_end_bit:int, order:int):
        self.category=[]
        self.order=order

        self.file_start_bit=file_start_bit
        self.file_end_bit=file_end_bit
        pass


class Logs:
    path:str
    file_name:str
    logs:list[Log]
    logs_category:Mapping[str,list[Log]]
    is_loud=False
    is_current_loud=False

    class _MessageIter:
        logs:list[Log]
        i=0

        def __init__(self,logs:list[Log]):
            self.logs=logs

        def __iter__(self):
            self.i=0

        def __next__(self)->Union[Log, int]:
            result= (self.logs[self.i],self.i)
            i+=1
            return result

    class _CheckCategoryResult:
        is_category:bool
        category:re.Match
        iter:Iterator[Match[str]]
        def __init__(self,is_category:bool,first_category,iter:Iterator[Match[str]] ):
            self.is_category=is_category
            self.category=first_category
            self.iter=iter
            pass
        def __eq__(self, value):
            value_type=type(value)
            if(value_type==bool):
                return self.is_category==value
            return self==value 

    def _add_category(self, id:int, category:str):
        # print("log current categoru:"+str(self.logs[id].category))
        # print(f"logs existens ")
        self.logs[id].category.append(category)
        if category in self.logs_category.keys():
            self.logs_category[category].append(self.logs[id])
            # print(f"Add existing category {category}, "+
                #   f"len {len(self.logs_category[category])}, Log {id}")
        else:
            # print(f"Add new category {category}, Log {id}")
            self.logs_category.update({category:[self.logs[id]]})

    def _check_category(self, line:str):
        category_iter:Iterator[Match[str]]=re.finditer("[0-9a-zA-Z]+: ",line)
        try:
            first_category:re.Match=next(category_iter)
            # print(f"First category: {first_category.group()}")
            return Logs._CheckCategoryResult(True,first_category,category_iter)
        except StopIteration:
            return False
    def _categories_add_from_iter(self, id:int, iter:Iterator[Match[str]] )->int:#return end categor
        message_start:int=0
        for category in iter:
            print(f"Find Category: {category.group()}")
            self._add_category(id,category.group()[:-2])
            message_start=category.end()
        return message_start
     
    def _categories_add(self, id:int, line:str )->int:#return end categor
        # print(f"Check line: {line}")
        category_iter:Iterator[Match[str]]=re.finditer("[0-9a-zA-Z]+: ",line)
        
        return self._categories_add_from_iter(id,category_iter)

    def filtr_list(self,code:CodeType,logs:list[Log]=None)->list[Log]:
        if(logs==None):
            logs=self.logs
        return([log for log in logs (code)])

    def create_message(self, code:CodeType, logs:list[Log])->str:
        pool=Pool(5)
        result=[None]*len(logs)
        def fn(log,i):
           result[i]=eval(code)

        pool.map(fn,self._MessageIter(logs))
    
    def select_category(self,categories:list[str])->list[Log]:
        table_len=0
        for category in categories:
            table_len+=len(self.logs_category[category])
        result=[None]*table_len
        i_category= [0 for _ in categories]
        for i in range(len(result)):
            curent_small_logs=[self.logs_category[categories[j][i_category[j]]] 
                               for j in range(len(categories))]
            min=curent_small_logs[0]
            min_id=0
            for j in range(1,len(curent_small_logs)):
                if( curent_small_logs[j]<min):
                    min=curent_small_logs[j]
                    min_id=j
            if(i!=0):
                if(min==result[i-1]):
                    curent_small_logs[min_id]+=1
            curent_small_logs[min_id]+=1
            result[i]= self.logs[min]
        return result

    def cut_start_end_logs(self,logs:list[Log],start:CodeType=None,end:CodeType=None)->list[Log]:
        is_start=True if start==None else False
        is_end=False if end==None else True
        result=[]

        for i in range(len(logs)):
            log=logs[i]
            if(not is_start):
                is_start= eval(start) if start!=None else False
            else:
                if(not is_end):
                    is_end= eval(end) if start!=None else False
            if(is_end):
                is_start=False
            if(is_start):
                result.append(log)

        return result

    def __init__(self, file_name:str):
        self.file_name=file_name

        self.is_current_loud=True

        path_to_logs=unreal.Paths.project_saved_dir()+"/Logs/"
        f=open(path_to_logs+file_name,"r")
        f.seek(25551)
        # f.seek(113446)
        current_message=""
        i=0
        line = f.readline()
        self.logs=[]
        self.logs_category={}
        self.logs.append(Log(0,0,0))
        old_tall=f.tell()
        # print(f"Start createlog {len(self.logs)-1}")
        while line:
            line = f.readline()
            # print(f"Start read line: {line}")
            if(line[0]=="["and line[24]=="]"):
                # print(f"file tell:{f.tell()}")
                data:DateLog=None
                id:int=-1
                try:
                    # print(line[1:24])
                    data=DateLog.create_form_str(line[1:24])
                    # print("ID:"+line[26:29])
                    id=int(line[26:29])
                except:
                    # print("Not Match")
                    pass
                if(data!=None):
                    self.logs[-1].message=current_message
                    self.logs.append(Log(old_tall,f.tell(),len(self.logs)))
                    current_id=len(self.logs)-1
                    self.logs[current_id].data=data
                    self.logs[current_id].id=id
                    print(f"serch {f.tell()}: "+str(line[30:]))
                    current_message=(line[self._categories_add(current_id,line[30:])+30:])
                    print("category: "+str(self.logs[current_id].category))
                else:
                    current_message+=str(line)

            else: 
                # message_start=0
                if(line[0]!=" "):
                    category_check=self._check_category(line)
                    if(category_check==True):
                        self.logs[-1].message=current_message
                        self.logs.append(Log(old_tall,f.tell(),len(self.logs)))
                        # print(f"Start createlog {len(self.logs)-1}")
                        current_id=len(self.logs)-1
                        self._add_category(current_id,category_check.category.group()[:-2])
                        message_start=self._categories_add_from_iter(current_id,category_check.iter)
                        if(message_start==0):
                            current_message=(line[category_check.category.end():])
                        else:
                            current_message=(line[message_start:])
                    else:
                        current_message+=str(line)
                else:
                    current_message+=str(line)
                    # break
            i+=1
             
            if(i>8):
                break
            # print(f"End read line: {line}")
            # print(f.tell())        
        self.is_loud=True
        self.is_current_loud=False
        f.close
 