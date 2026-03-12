import os
import unreal 
import json
from Content.Tool.py_logs import Logs, Log
from types import CodeType

class PyLogUI():
    wiget=None

    logs:Logs=None

    condition_code:CodeType
    format_code:CodeType
    main_file:str
    files:list[str]
    main_file_index:int
    category_status:dict={"all":True}

    filtr_start:CodeType=None
    filtr_end:CodeType=None
    filtr:CodeType=None
    mesage_creator:CodeType=None

    def set_main_file(self,selection_item,selection_type):
        self.main_file=selection_item

    def add_unique_option(self,obiect:unreal.EditorUtilityComboBoxString,option:str):
        is_in=False
        for i in range(obiect.get_option_count()):
            if(obiect.get_option_at_index(i)==option):
                is_in=True
                break
        if(not is_in):
            obiect.add_option(option)
        return is_in


    def setup_files(self):
        self.files=get_logs_files()
        self.main_file=(project_name+".log")
        self.main_file_index=self.files.index(self.main_file)

        file_selector:unreal.EditorUtilityComboBoxString=(
            self.wiget.find_child_widget_by_name("FileSelector"))
        # print(file_selector.__dir__())

        for file in self.files:
            self.add_unique_option(file_selector,file)
        file_selector.set_selected_option(self.main_file)

        # print(file_selector.on_selection_changed.__dir__())
        file_selector.on_selection_changed.clear()
        file_selector.on_selection_changed.add_callable(self.set_main_file)

    def setup_wiget(self):
        editor_utility_subsystem=unreal.get_editor_subsystem(
            unreal.EditorUtilitySubsystem)

        wiget_blueprint=unreal.get_editor_subsystem(
            unreal.EditorAssetSubsystem).load_asset("/Game/Tool/PyLog.PyLog")

        nlog_wiget=editor_utility_subsystem.find_utility_widget_from_blueprint(
            wiget_blueprint)

        if(not unreal.SystemLibrary.is_valid( nlog_wiget)):
            nlog_wiget=editor_utility_subsystem.spawn_and_register_tab(wiget_blueprint)
        self.wiget=nlog_wiget

    def text_update(self):
        text_block:unreal.RichTextBlock= self.wiget.find_child_widget_by_name("SelectLog")
        # print(text_block.text)
        text:str="".join([(x.message) for x in self.logs.logs[:-1]])
        text_block.set_text(text)

    def load(self):
        if(self.logs==None):
            self.logs= Logs(self.main_file)
        else:
            if(self.logs.file_name!=self.main_file):
                self.logs= Logs(self.main_file)
        self.text_update()
    
    def __init__(self):
        self.setup_wiget()
        self.setup_files()
        self.load()
        self.bind_event()
        self.setup_category_ui()
        pass

    #UI
    def update_condition(self,text:unreal.Text):
        if(text==""):
            text_block.text=""
            self.condition_code=None
            return
        text_block:unreal.RichTextBlock=(
            self.wiget.find_child_widget_by_name("TextConditionInfo"))
        
        log2=Log(0,0,0)
        log3=Log(1,0,0)
        log=log2
        logs=[log2,log3]
        i=0
        log.message="hello"
        try:
            c=compile(str(text),"","eval")
            result:any=eval(c)
            if(type(result)is bool):
                text_block.text=""
                self.condition_code=c
                return
            else:
                text_block.text="<Error>"+"Condition schoud by bool"+"</Error>"
        except Exception as e:
            text_block.text="<Error>"+e+"</Error>"

    def update_format(self,text:unreal.Text):
        log=Log(0,0,0)
        log2=Log(1,0,0)
        logs=[log,logs]
        i=0
        log.message="hello"
        c=compile(str(text),"","eval")
        print(eval(c))

        pass

    def update_start(self,text:unreal.Text):
        pass

    def update_end(self,text:unreal.Text):
        pass

    def create_text():
        pass

    def update_category(self,category:str,status:bool):
        print(category)
        pass
    def start_filtr(self):
        res= self.logs.select_category(self.category_status.keys())
        res=self.logs.cut_start_end_logs(res,self.filtr_start,self.filtr_end)
        res=self.logs.filtr_list(self.filtr,res)
        t=self.logs.create_message(self.mesage_creator,res)
        print(t)
        pass

    def bind_event(self):
        loud_button:unreal.EditorUtilityButton=(
            self.wiget.find_child_widget_by_name("LoudButton"))
        loud_button.on_pressed.clear()
        loud_button.on_pressed.add_callable(self.load)

        start_button:unreal.EditorUtilityButton=(
            self.wiget.find_child_widget_by_name("StartButton"))
        start_button.on_pressed.clear()
        start_button.on_pressed.add_callable(self.start_filtr)
        
        edit_text:unreal.EditorUtilityMultiLineEditableTextBox=(
            self.wiget.find_child_widget_by_name("TextFormat"))
        edit_text.on_text_changed.clear()
        edit_text.on_text_changed.add_callable(self.update_format)

        edit_text:unreal.EditorUtilityMultiLineEditableTextBox=(
            self.wiget.find_child_widget_by_name("TextCondition"))
        edit_text.on_text_changed.clear()
        edit_text.on_text_changed.add_callable(self.update_condition)

        edit_text:unreal.EditorUtilityMultiLineEditableTextBox=(
            self.wiget.find_child_widget_by_name("TextStart"))
        edit_text.on_text_changed.clear()
        edit_text.on_text_changed.add_callable(self.update_start)

        edit_text:unreal.EditorUtilityMultiLineEditableTextBox=(
            self.wiget.find_child_widget_by_name("TextEnd"))
        edit_text.on_text_changed.clear()
        edit_text.on_text_changed.add_callable(self.update_end)

        # print(self.wiget.__dir__())
    #END UI 
    def setup_category_ui(self):
        categories=self.logs.logs_category.keys()
        category_len=len(categories)
        status=[True]*category_len
        i=0
        for category in categories:
            if (self.category_status.__contains__(category)):
                status[i]=self.category_status[categories]
            else:
                self.category_status.update({category:True})
            i+=1
        a=(self.wiget.call_method("SetCategories",(categories,status)) )
        for category in categories: 
            
            chack_box=(a[2][category].find_child_widget_by_name("CheckBox"))
            chack_box.on_check_state_changed.clear()
            auto=lambda x:(self.update_category(category,x))
            chack_box.on_check_state_changed.add_callable(auto)
        # b.on_switch_category.clear()
        # b.on_switch_category.add_collable(self.update_category)
    

def get_logs_files()->list[str]:
    new_logs_file:list[str]=[]
    logs_path=os.listdir(path_to_logs)
    for path in logs_path:
        if(not path.endswith(".log")):
            continue
        if(not os.path.isfile(path_to_logs+path)):
            continue
        if(not path.startswith(project_name)):
            continue
        new_logs_file.append(path)
    return new_logs_file

#15.14.4-0.0.27:121 

# global py_log_ui
# editor_utility_subsystem=unreal.get_editor_subsystem(unreal.EditorUtilitySubsystem)
# wiget_blueprint=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem).load_asset("/Game/Tool/NLog.NLog")
# try:
#     nlog_wiget
#     if(nlog_wiget.get_is_visible()):
#         wiget=nlog_wiget
#     else:
#         nlog_wiget=editor_utility_subsystem.find_utility_widget_from_blueprint(wiget_blueprint)
#         if(not unreal.SystemLibrary.is_valid( nlog_wiget)):
#             nlog_wiget=editor_utility_subsystem.spawn_and_register_tab(wiget_blueprint)
#         wiget=nlog_wiget
# except :#NameError:
#     nlog_wiget=editor_utility_subsystem.find_utility_widget_from_blueprint(wiget_blueprint)
#     if(not unreal.SystemLibrary.is_valid( nlog_wiget)):
#         nlog_wiget=editor_utility_subsystem.spawn_and_register_tab(wiget_blueprint)
#     wiget=nlog_wiget


logs_backup:list[str]=[]
logs_file:str
project_name:str
path_to_logs=unreal.Paths.project_saved_dir()+"/Logs/"
# def __init__(self):
project_path=unreal.Paths.project_dir()
paths:list[str]=os.listdir(project_path)
for path in paths:
    if (not path.endswith(".uproject")):
        continue
    with open(project_path+"/"+path) as f:
        a=json.load(f)
        project_name = a["Modules"][0]["Name"]
        f.close()
        exit

PyLogUI()
