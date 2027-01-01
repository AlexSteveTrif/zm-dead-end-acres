// The hidden quest. Twenty novels lie around the park, each game in other places. Whoever finds all of them opens the
// bookcase at Marguerite's, and the Ray Gun on the wall behind it can be bought.
// It's a secret, so the game never says what it's for, which books are left, or where they are. They glow green, like the
// cheeseburgers. You hold the use button at one, a page turns, and you see how many you have: "4 / 20", and nothing else. Only
// when the last one is found can you hear and feel something, everywhere.
// In co-op the books count for everybody together.
// tools/library.py has the hiding places and checks that somebody can reach and see each one.

#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_magicbox;
#using scripts\zm\_zm_score;
#using scripts\zm\_zm_utility;
#using scripts\zm\_zm_weapons;

#using scripts\zm\dea_button;

#namespace dea_novels;

#precache( "model", "dea_novel_01" );
#precache( "model", "dea_novel_02" );
#precache( "model", "dea_novel_03" );
#precache( "model", "dea_novel_04" );
#precache( "model", "dea_novel_05" );
#precache( "model", "dea_novel_06" );
#precache( "model", "dea_novel_07" );
#precache( "model", "dea_novel_08" );
#precache( "model", "dea_novel_09" );
#precache( "model", "dea_novel_10" );
#precache( "model", "dea_novel_11" );
#precache( "model", "dea_novel_12" );
#precache( "model", "dea_novel_13" );
#precache( "model", "dea_novel_14" );
#precache( "model", "dea_novel_15" );
#precache( "model", "dea_novel_16" );
#precache( "model", "dea_novel_17" );
#precache( "model", "dea_novel_18" );
#precache( "model", "dea_novel_19" );
#precache( "model", "dea_novel_20" );
#precache( "fx", "zombie/fx_powerup_on_green_zmb" );

#define NOVELS_NEEDED 20
#define NOVEL_SIZE 1.15
#define NOVEL_REACH 64			// how far away you can be, along the floor
#define NOVEL_LOOK 0.8			// how well you have to look at it. 1 is exactly
#define HOLD_CHECKS 5			// twenty of these a second
#define RAYGUN_COST 5000
#define BOOKCASE_SLIDES 24		// how far it moves aside, in inches
#define BOOKCASE_SECONDS 3.2

function start()
{
	level._effect[ "novel_glow" ] = "zombie/fx_powerup_on_green_zmb";	// on the books, and later on the Ray Gun
	level.novels_out = [];		// the ones nobody has found yet
	level.novels_found = 0;

	// For testing without looking for all of them: "set dea_novels 1" before the map starts makes one enough
	level.novels_needed = GetDvarInt( "dea_novels" );

	if ( level.novels_needed < 1 || level.novels_needed > NOVELS_NEEDED )
	{
		level.novels_needed = NOVELS_NEEDED;
	}

	scatter();
	level thread watch_players();
}

// One book in every area first, so the whole park has to be open. The rest go anywhere
function scatter()
{
	spots = array::randomize( struct::get_array( "novel_spot", "targetname" ) );
	picked = [];
	areas = [];

	foreach ( spot in spots )
	{
		if ( !isdefined( areas[ spot.script_noteworthy ] ) )
		{
			areas[ spot.script_noteworthy ] = true;
			spot.has_novel = true;
			picked[ picked.size ] = spot;
		}
	}

	foreach ( spot in spots )
	{
		if ( picked.size >= NOVELS_NEEDED )
		{
			break;
		}

		if ( !IS_TRUE( spot.has_novel ) )
		{
			spot.has_novel = true;
			picked[ picked.size ] = spot;
		}
	}

	titles = [];

	for ( n = 1; n <= NOVELS_NEEDED; n++ )
	{
		titles[ titles.size ] = "dea_novel_" + ( n < 10 ? "0" : "" ) + n;
	}

	titles = array::randomize( titles );

	for ( n = 0; n < picked.size && n < titles.size; n++ )
	{
		novel = util::spawn_model( titles[ n ], picked[ n ].origin, picked[ n ].angles );
		novel SetScale( NOVEL_SIZE );
		level.novels_out[ level.novels_out.size ] = novel;
		novel thread glow();
	}
}

// The same soft green as the power-ups and the cheeseburgers have. It can only start once the game is running
// self = a book
function glow()
{
	self endon( "death" );

	level flag::wait_till( "start_zombie_round_logic" );
	self.glow = util::spawn_model( "tag_origin", self.origin + ( 0, 0, 4 ), ( 0, 0, 0 ) );
	PlayFXOnTag( level._effect[ "novel_glow" ], self.glow, "tag_origin" );
}

// There's nothing that says you can take one, because it's a secret. So this looks at who is holding theirs, and what's in front of them
function watch_players()
{
	level endon( "all_novels_found" );

	while ( true )
	{
		wait 0.05;

		foreach ( player in GetPlayers() )
		{
			if ( !isdefined( player.novel_hold ) || !player UseButtonPressed() )
			{
				player.novel_hold = 0;
				continue;
			}

			player.novel_hold++;

			// Once for each time you hold it, so one long press doesn't empty a whole table
			if ( player.novel_hold != HOLD_CHECKS || !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() )
			{
				continue;
			}

			novel = player novel_in_front();

			if ( isdefined( novel ) )
			{
				take( novel );
			}
		}
	}
}

// self = a player. The closest book they can reach, are looking at, and can really see
function novel_in_front()
{
	eye = self util::get_eye();
	facing = AnglesToForward( self GetPlayerAngles() );
	best = undefined;
	closest = NOVEL_REACH;

	foreach ( novel in level.novels_out )
	{
		far = Distance2D( self.origin, novel.origin );
		up = novel.origin[ 2 ] - self.origin[ 2 ];

		if ( far >= closest || up < -24 || up > 72 )
		{
			continue;
		}

		middle = novel.origin + ( 0, 0, 2 );

		if ( VectorDot( facing, VectorNormalize( middle - eye ) ) > NOVEL_LOOK && SightTracePassed( eye, middle, false, novel ) )
		{
			best = novel;
			closest = far;
		}
	}

	return best;
}

function take( novel )
{
	PlaySoundAtPosition( "dea_page", novel.origin );
	ArrayRemoveValue( level.novels_out, novel );

	if ( isdefined( novel.glow ) )
	{
		novel.glow Delete();
	}

	novel Delete();
	level.novels_found++;
	IPrintLnBold( level.novels_found + " / " + level.novels_needed );	// that's all anybody gets to know

	if ( level.novels_found >= level.novels_needed )
	{
		level thread open_bookcase();
		level notify( "all_novels_found" );
	}
}

// The bookcase and the pile of books on it slide along the wall. You can hear it in the whole park, and where it comes from
function open_bookcase()
{
	prize = struct::get( "novel_prize", "targetname" );

	wait 1.2;
	PlaySoundAtPosition( "dea_bookcase", prize.origin );
	Earthquake( 0.22, BOOKCASE_SECONDS, prize.origin, 9000 );

	weapon = GetWeapon( "ray_gun" );
	gun = zm_utility::spawn_weapon_model( weapon, undefined, prize.origin, prize.angles );
	glow = util::spawn_model( "tag_origin", prize.origin, ( 0, 0, 0 ) );
	PlayFXOnTag( level._effect[ "novel_glow" ], glow, "tag_origin" );

	foreach ( piece in GetEntArray( "novel_bookcase", "targetname" ) )
	{
		piece MoveTo( piece.origin - ( BOOKCASE_SLIDES, 0, 0 ), BOOKCASE_SECONDS, 0.5, 0.3 );
	}

	wait BOOKCASE_SECONDS;
	level thread sell( weapon );
}

// Everybody can buy it, as often as they like. Somebody who has one already gets it filled up
function sell( weapon )
{
	reach = struct::get( "novel_reach", "targetname" );
	trig = dea_button::make( reach.origin, 56 );
	trig SetHintString( "Hold ^3[{+activate}]^7 for the Ray Gun [Cost: " + RAYGUN_COST + "]" );

	while ( true )
	{
		trig waittill( "trigger", player );

		if ( !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() || !player zm_magicbox::can_buy_weapon() || player zm_utility::has_powerup_weapon() )
		{
			wait 0.1;
			continue;
		}

		if ( !player zm_score::can_player_purchase( RAYGUN_COST ) )
		{
			zm_utility::play_sound_at_pos( "no_purchase", trig.origin );
			player zm_audio::create_and_play_dialog( "general", "outofmoney" );
			wait 0.5;
			continue;
		}

		if ( player zm_weapons::has_weapon_or_upgrade( weapon ) )
		{
			theirs = weapon;

			if ( player zm_weapons::has_upgrade( weapon ) )
			{
				theirs = level.zombie_weapons[ weapon ].upgrade;
			}

			if ( !player zm_weapons::ammo_give( theirs ) )	// it's full, so it costs nothing
			{
				zm_utility::play_sound_at_pos( "no_purchase", trig.origin );
				wait 0.5;
				continue;
			}

			player zm_score::minus_to_player_score( RAYGUN_COST );
		}
		else
		{
			player zm_score::minus_to_player_score( RAYGUN_COST );
			zm_utility::play_sound_at_pos( "purchase", trig.origin );
			player zm_weapons::weapon_give( weapon );
		}

		wait 0.5;
	}
}
