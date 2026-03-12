// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "Framework/Commands/Commands.h"
#include "UnrealPythonLogParserStyle.h"

class FUnrealPythonLogParserCommands : public TCommands<FUnrealPythonLogParserCommands>
{
public:

	FUnrealPythonLogParserCommands()
		: TCommands<FUnrealPythonLogParserCommands>(TEXT("UnrealPythonLogParser"), NSLOCTEXT("Contexts", "UnrealPythonLogParser", "UnrealPythonLogParser Plugin"), NAME_None, FUnrealPythonLogParserStyle::GetStyleSetName())
	{
	}

	// TCommands<> interface
	virtual void RegisterCommands() override;

public:
	TSharedPtr< FUICommandInfo > PluginAction;
};
