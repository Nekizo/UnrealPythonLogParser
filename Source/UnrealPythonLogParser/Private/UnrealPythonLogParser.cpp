// Copyright Epic Games, Inc. All Rights Reserved.

#include "UnrealPythonLogParser.h"
#include "UnrealPythonLogParserStyle.h"
#include "UnrealPythonLogParserCommands.h"
#include "Misc/MessageDialog.h"
#include "ToolMenus.h"

static const FName UnrealPythonLogParserTabName("UnrealPythonLogParser");

#define LOCTEXT_NAMESPACE "FUnrealPythonLogParserModule"

void FUnrealPythonLogParserModule::StartupModule()
{
	// This code will execute after your module is loaded into memory; the exact timing is specified in the .uplugin file per-module
	
	FUnrealPythonLogParserStyle::Initialize();
	FUnrealPythonLogParserStyle::ReloadTextures();

	FUnrealPythonLogParserCommands::Register();
	
	PluginCommands = MakeShareable(new FUICommandList);

	PluginCommands->MapAction(
		FUnrealPythonLogParserCommands::Get().PluginAction,
		FExecuteAction::CreateRaw(this, &FUnrealPythonLogParserModule::PluginButtonClicked),
		FCanExecuteAction());

	UToolMenus::RegisterStartupCallback(FSimpleMulticastDelegate::FDelegate::CreateRaw(this, &FUnrealPythonLogParserModule::RegisterMenus));
}

void FUnrealPythonLogParserModule::ShutdownModule()
{
	// This function may be called during shutdown to clean up your module.  For modules that support dynamic reloading,
	// we call this function before unloading the module.

	UToolMenus::UnRegisterStartupCallback(this);

	UToolMenus::UnregisterOwner(this);

	FUnrealPythonLogParserStyle::Shutdown();

	FUnrealPythonLogParserCommands::Unregister();
}

void FUnrealPythonLogParserModule::PluginButtonClicked()
{
	// Put your "OnButtonClicked" stuff here
	FText DialogText = FText::Format(
							LOCTEXT("PluginButtonDialogText", "Add code to {0} in {1} to override this button's actions"),
							FText::FromString(TEXT("FUnrealPythonLogParserModule::PluginButtonClicked()")),
							FText::FromString(TEXT("UnrealPythonLogParser.cpp"))
					   );
	FMessageDialog::Open(EAppMsgType::Ok, DialogText);
}

void FUnrealPythonLogParserModule::RegisterMenus()
{
	// Owner will be used for cleanup in call to UToolMenus::UnregisterOwner
	FToolMenuOwnerScoped OwnerScoped(this);

	{
		UToolMenu* Menu = UToolMenus::Get()->ExtendMenu("LevelEditor.MainMenu.Window");
		{
			FToolMenuSection& Section = Menu->FindOrAddSection("WindowLayout");
			Section.AddMenuEntryWithCommandList(FUnrealPythonLogParserCommands::Get().PluginAction, PluginCommands);
		}
	}

	{
		UToolMenu* ToolbarMenu = UToolMenus::Get()->ExtendMenu("LevelEditor.LevelEditorToolBar.PlayToolBar");
		{
			FToolMenuSection& Section = ToolbarMenu->FindOrAddSection("PluginTools");
			{
				FToolMenuEntry& Entry = Section.AddEntry(FToolMenuEntry::InitToolBarButton(FUnrealPythonLogParserCommands::Get().PluginAction));
				Entry.SetCommandList(PluginCommands);
			}
		}
	}
}

#undef LOCTEXT_NAMESPACE
	
IMPLEMENT_MODULE(FUnrealPythonLogParserModule, UnrealPythonLogParser)