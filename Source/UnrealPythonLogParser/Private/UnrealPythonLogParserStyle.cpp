// Copyright Epic Games, Inc. All Rights Reserved.

#include "UnrealPythonLogParserStyle.h"
#include "UnrealPythonLogParser.h"
#include "Framework/Application/SlateApplication.h"
#include "Styling/SlateStyleRegistry.h"
#include "Slate/SlateGameResources.h"
#include "Interfaces/IPluginManager.h"
#include "Styling/SlateStyleMacros.h"

#define RootToContentDir Style->RootToContentDir

TSharedPtr<FSlateStyleSet> FUnrealPythonLogParserStyle::StyleInstance = nullptr;

void FUnrealPythonLogParserStyle::Initialize()
{
	if (!StyleInstance.IsValid())
	{
		StyleInstance = Create();
		FSlateStyleRegistry::RegisterSlateStyle(*StyleInstance);
	}
}

void FUnrealPythonLogParserStyle::Shutdown()
{
	FSlateStyleRegistry::UnRegisterSlateStyle(*StyleInstance);
	ensure(StyleInstance.IsUnique());
	StyleInstance.Reset();
}

FName FUnrealPythonLogParserStyle::GetStyleSetName()
{
	static FName StyleSetName(TEXT("UnrealPythonLogParserStyle"));
	return StyleSetName;
}


const FVector2D Icon16x16(16.0f, 16.0f);
const FVector2D Icon20x20(20.0f, 20.0f);

TSharedRef< FSlateStyleSet > FUnrealPythonLogParserStyle::Create()
{
	TSharedRef< FSlateStyleSet > Style = MakeShareable(new FSlateStyleSet("UnrealPythonLogParserStyle"));
	Style->SetContentRoot(IPluginManager::Get().FindPlugin("UnrealPythonLogParser")->GetBaseDir() / TEXT("Resources"));

	Style->Set("UnrealPythonLogParser.PluginAction", new IMAGE_BRUSH_SVG(TEXT("PlaceholderButtonIcon"), Icon20x20));
	return Style;
}

void FUnrealPythonLogParserStyle::ReloadTextures()
{
	if (FSlateApplication::IsInitialized())
	{
		FSlateApplication::Get().GetRenderer()->ReloadTextureResources();
	}
}

const ISlateStyle& FUnrealPythonLogParserStyle::Get()
{
	return *StyleInstance;
}
