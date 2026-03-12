// Copyright Epic Games, Inc. All Rights Reserved.

#include "UnrealPythonLogParserCommands.h"

#define LOCTEXT_NAMESPACE "FUnrealPythonLogParserModule"

void FUnrealPythonLogParserCommands::RegisterCommands()
{
	UI_COMMAND(PluginAction, "UnrealPythonLogParser", "Execute UnrealPythonLogParser action", EUserInterfaceActionType::Button, FInputChord());
}

#undef LOCTEXT_NAMESPACE
